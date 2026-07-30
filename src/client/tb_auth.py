import logging
import requests
from typing import Optional

log = logging.getLogger("tb_exporter.tb_auth")

class ThingsBoardAuth:
    def __init__(self, base_url: str, username: str, password: str, timeout: int = 60, verify_tls: bool = True):
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.timeout = timeout
        self.verify_tls = verify_tls
        self._token: Optional[str] = None

    @property
    def token(self) -> str:
        if not self._token:
            self.login()
        return self._token  # type: ignore

    def login(self) -> str:
        url = f"{self.base_url}/api/auth/login"
        payload = {"username": self.username, "password": self.password}
        log.info("Autenticando en ThingsBoard...")
        r = requests.post(url, json=payload, timeout=self.timeout, verify=self.verify_tls)
        r.raise_for_status()
        data = r.json()
        token = data.get("token") or data.get("jwtToken") or data.get("accessToken")
        if not token:
            raise RuntimeError("No se encontró token JWT en la respuesta de login.")
        self._token = token
        return token

    def auth_headers(self) -> dict:
        return {"X-Authorization": f"Bearer {self.token}"}

    def handle_unauthorized(self):
        # Forzar re-login
        self._token = None
