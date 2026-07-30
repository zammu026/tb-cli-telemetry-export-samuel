import logging
import time
from typing import List, Dict, Any, Optional
import requests

from src.client.tb_auth import ThingsBoardAuth
from src.client.models import Device

log = logging.getLogger("tb_exporter.tb_api")


class ThingsBoardAPI:
    def __init__(self, auth: ThingsBoardAuth):
        self.auth = auth
        self._cached_user: Optional[Dict[str, Any]] = None

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[dict] = None,
        json: Optional[dict] = None,
        retries: int = 5,
    ) -> requests.Response:
        url = f"{self.auth.base_url}{path}"
        backoff = 1.0
        for attempt in range(retries):
            headers = self.auth.auth_headers()
            try:
                r = requests.request(
                    method,
                    url,
                    headers=headers,
                    params=params,
                    json=json,
                    timeout=self.auth.timeout,
                    verify=self.auth.verify_tls,
                )

                if r.status_code == 401:
                    log.warning("401 Unauthorized. Re-autenticando...")
                    self.auth.handle_unauthorized()
                    self._cached_user = None
                    continue

                if r.status_code in (429, 502, 503, 504):
                    log.warning(
                        "HTTP %s en %s. Reintento %s/%s en %.1fs",
                        r.status_code,
                        path,
                        attempt + 1,
                        retries,
                        backoff,
                    )
                    time.sleep(backoff)
                    backoff = min(backoff * 2, 30)
                    continue

                r.raise_for_status()
                return r

            except requests.RequestException as e:
                if attempt == retries - 1:
                    raise
                log.warning(
                    "Error request (%s). Reintento %s/%s en %.1fs",
                    e,
                    attempt + 1,
                    retries,
                    backoff,
                )
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)

        raise RuntimeError("Request failed after retries")

    # ---------------------------
    # Identity / privilege level
    # ---------------------------
    def get_current_user(self) -> Dict[str, Any]:
        """
        Devuelve el usuario actual autenticado (/api/auth/user).
        Cacheado para evitar llamadas repetidas.
        """
        if self._cached_user is None:
            r = self._request("GET", "/api/auth/user")
            self._cached_user = r.json()
        return self._cached_user

    def _authority(self) -> str:
        user = self.get_current_user()
        return str(user.get("authority") or "").upper()

    # ---------------------------
    # Device lookup (name → Device)
    # ---------------------------
    def get_device_by_name(self, name: str) -> Optional[Device]:
        authority = str(self.get_current_user().get("authority") or "").upper()
        if authority == "CUSTOMER_USER":
            return self._get_customer_device_by_name(name)
        return self._get_tenant_device_by_name(name)


    def _get_customer_id_for_current_user(self) -> Optional[str]:
        user = self.get_current_user()
        customer = user.get("customerId")
        # ThingsBoard suele devolver customerId como objeto con campo 'id'
        # e.g. {"entityType":"CUSTOMER","id":"..."}
        if isinstance(customer, dict):
            cid = customer.get("id") or customer.get("entityId")
            if isinstance(cid, str) and cid:
                return cid
        # algunos despliegues pueden devolver string directo
        if isinstance(customer, str) and customer:
            return customer
        return None


    def _get_customer_device_by_name(self, name: str) -> Optional[Device]:
        customer_id = self._get_customer_id_for_current_user()
        if not customer_id:
            log.error("Usuario CUSTOMER_USER sin customerId disponible en /api/auth/user.")
            return None

        page = 0
        page_size = 50

        while True:
            params = {
                "pageSize": page_size,
                "page": page,
                "textSearch": name,
                "sortProperty": "name",
                "sortOrder": "ASC",
            }
            r = self._request("GET", f"/api/customer/{customer_id}/devices", params=params)
            data = r.json()

            if not isinstance(data, dict) or "data" not in data:
                break

            items = data.get("data") or []
            for it in items:
                d = self._parse_device(it)
                if d.name == name:
                    return d

            if data.get("hasNext"):
                page += 1
            else:
                break

        return None

    def _get_tenant_device_by_name(self, name: str) -> Optional[Device]:
        """
        Mantiene tu lógica tenant, pero encapsulada aquí.
        """
        # 1) Intento endpoint exacto (si está soportado en esa versión)
        try:
            r = self._request("GET", "/api/tenant/devices", params={"deviceName": name})
            data = r.json()
            if data and isinstance(data, dict) and data.get("id"):
                return self._parse_device(data)
        except Exception:
            pass

        # 2) Fallback textSearch paginado
        page = 0
        page_size = 50
        while True:
            params = {
                "pageSize": page_size,
                "page": page,
                "textSearch": name,
                "sortProperty": "name",
                "sortOrder": "ASC",
            }
            r = self._request("GET", "/api/tenant/devices", params=params)
            data = r.json()
            if not isinstance(data, dict) or "data" not in data:
                break

            items = data.get("data") or []
            for it in items:
                d = self._parse_device(it)
                if d.name == name:
                    return d

            if data.get("hasNext"):
                page += 1
            else:
                break

        return None

    def _parse_device(self, obj: Dict[str, Any]) -> Device:
        did = obj["id"]["id"] if isinstance(obj.get("id"), dict) else obj.get("id")
        return Device(
            id=did,
            name=obj.get("name"),
            label=obj.get("label"),
            type=obj.get("type"),
        )

    # ---------------------------
    # Telemetry
    # ---------------------------
    def get_timeseries_keys(self, device_id: str) -> List[str]:
        r = self._request(
            "GET", f"/api/plugins/telemetry/DEVICE/{device_id}/keys/timeseries"
        )
        data = r.json()
        if isinstance(data, list):
            return [str(k) for k in data]
        return []

    def get_timeseries(
        self,
        device_id: str,
        key: str,
        start_ts: int,
        end_ts: int,
        limit: int,
        aggregation: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        params: Dict[str, Any] = {
            "keys": key,
            "startTs": start_ts,
            "endTs": end_ts,
            "limit": limit,
        }
        if aggregation and aggregation.get("enabled"):
            # Algunos TB aceptan agg/interval
            params["agg"] = aggregation.get("method", "AVG")
            params["interval"] = aggregation.get("interval_ms")

        r = self._request(
            "GET", f"/api/plugins/telemetry/DEVICE/{device_id}/values/timeseries", params=params
        )
        data = r.json()
        series = data.get(key, []) if isinstance(data, dict) else []
        return series
