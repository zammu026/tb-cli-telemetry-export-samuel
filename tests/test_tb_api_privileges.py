import responses
from src.client.tb_auth import ThingsBoardAuth
from src.client.tb_api import ThingsBoardAPI

def _auth():
    a = ThingsBoardAuth("https://tb.example.com", "u", "p", timeout=5, verify_tls=True)
    a._token = "t"  # bypass login
    return a

@responses.activate
def test_customer_user_uses_customerid_endpoint():
    auth = _auth()
    api = ThingsBoardAPI(auth)

    responses.add(
        responses.GET,
        "https://tb.example.com/api/auth/user",
        json={"authority": "CUSTOMER_USER", "customerId": {"entityType": "CUSTOMER", "id": "C1"}},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/customer/C1/devices",
        json={"data": [{"id": {"id": "D1"}, "name": "SENSOR_001", "type": "default"}], "hasNext": False},
        status=200,
    )

    d = api.get_device_by_name("SENSOR_001")
    assert d is not None
    assert d.id == "D1"

@responses.activate
def test_tenant_admin_uses_tenant_endpoint_textsearch():
    auth = _auth()
    api = ThingsBoardAPI(auth)

    responses.add(
        responses.GET,
        "https://tb.example.com/api/auth/user",
        json={"authority": "TENANT_ADMIN"},
        status=200,
    )
    responses.add(
        responses.GET,
        "https://tb.example.com/api/tenant/devices",
        json={"data": [{"id": {"id": "D2"}, "name": "SENSOR_001", "type": "default"}], "hasNext": False},
        status=200,
    )

    d = api.get_device_by_name("SENSOR_001")
    assert d is not None
    assert d.id == "D2"
