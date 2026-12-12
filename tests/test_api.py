import requests

API_BASE = "https://automationexercise.com/api"
MAX_RESPONSE_TIME = 3.0


def test_api_01_get_all_products_list():
    """API-01: GET /api/productsList returns HTTP 200 and valid product schema."""
    res = requests.get(f"{API_BASE}/productsList", timeout=15)
    assert res.status_code == 200
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 200
    assert len(body["products"]) > 0
    sample = body["products"][0]
    for key in ("id", "name", "price", "brand", "category"):
        assert key in sample


def test_api_02_post_products_list_method_not_allowed():
    """API-02 (BUG-04): POST /api/productsList should return HTTP 405 transport status."""
    res = requests.post(f"{API_BASE}/productsList", timeout=15)
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME
    body = res.json()
    assert body["responseCode"] == 405
    # Exposes BUG-04: server returns HTTP 200 header despite JSON responseCode 405
    assert res.status_code == 405, f"BUG-04 Reproduced: Expected HTTP 405, got HTTP {res.status_code}"


def test_api_03_get_all_brands_list():
    """API-03: GET /api/brandsList returns HTTP 200 and valid brand objects."""
    res = requests.get(f"{API_BASE}/brandsList", timeout=15)
    assert res.status_code == 200
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 200
    assert len(body["brands"]) > 0
    assert "id" in body["brands"][0] and "brand" in body["brands"][0]


def test_api_04_post_search_product_valid():
    """API-04: POST /api/searchProduct with valid keyword returns matching items."""
    res = requests.post(f"{API_BASE}/searchProduct", data={"search_product": "top"}, timeout=15)
    assert res.status_code == 200
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 200
    assert len(body["products"]) > 0


def test_api_05_post_search_product_missing_parameter():
    """API-05: POST /api/searchProduct without search_product returns responseCode 400."""
    res = requests.post(f"{API_BASE}/searchProduct", timeout=15)
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 400
    assert "search_product parameter is missing" in body["message"]


def test_api_06_post_verify_login_valid_credentials():
    """API-06: POST /api/verifyLogin with valid credentials returns 'User exists!'."""
    res = requests.post(
        f"{API_BASE}/verifyLogin",
        data={"email": "SQATEST.sqa01@example.com", "password": "Pass@123"},
        timeout=15,
    )
    assert res.status_code == 200
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 200
    assert body["message"] == "User exists!"


def test_api_07_post_verify_login_invalid_credentials():
    """API-07: POST /api/verifyLogin with unregistered credentials returns responseCode 404."""
    res = requests.post(
        f"{API_BASE}/verifyLogin",
        data={"email": "nobody99_unregistered@example.com", "password": "WrongPassword1"},
        timeout=15,
    )
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 404
    assert body["message"] == "User not found!"


def test_api_08_delete_verify_login_unsupported_method():
    """API-08: DELETE /api/verifyLogin returns responseCode 405 unsupported method."""
    res = requests.delete(f"{API_BASE}/verifyLogin", timeout=15)
    assert res.elapsed.total_seconds() < MAX_RESPONSE_TIME

    body = res.json()
    assert body["responseCode"] == 405
    assert "This request method is not supported." in body["message"]
