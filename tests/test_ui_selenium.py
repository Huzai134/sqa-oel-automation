import csv
import os
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://automationexercise.com"


def load_login_data():
    csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "login_data.csv")
    with open(csv_path, mode="r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def driver():
    requests.post(
        f"{BASE_URL}/api/createAccount",
        data={
            "name": "SQA Test",
            "email": "SQATEST.sqa01@example.com",
            "password": "Pass@123",
            "title": "Mr",
            "birth_date": "19",
            "birth_month": "November",
            "birth_year": "2004",
            "firstname": "SQA",
            "lastname": "Test",
            "company": "NUML",
            "address1": "Street 1",
            "country": "United States",
            "zipcode": "10001",
            "state": "New York",
            "city": "New York City",
            "mobile_number": "03001234567",
        },
        timeout=15,
    )

    if os.getenv("CI", "").lower() == "true":
        options = ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        web_driver = webdriver.Chrome(options=options)
    else:
        options = EdgeOptions()
        options.add_argument("--start-maximized")
        web_driver = webdriver.Edge(options=options)

    web_driver.implicitly_wait(5)
    yield web_driver
    web_driver.quit()


def js_click(driver, element):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    driver.execute_script("arguments[0].click();", element)


def test_tc07_products_catalog_and_details(driver):
    """Automates TC-07: Verify product catalog listing and product detail page."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/products")

    heading = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".features_items h2.title")))
    assert "ALL PRODUCTS" in heading.text.upper()

    view_first = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='/product_details/1']")))
    js_click(driver, view_first)

    product_name = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".product-information h2")))
    product_price = driver.find_element(By.CSS_SELECTOR, ".product-information span span")
    assert product_name.text.strip() == "Blue Top"
    assert product_price.text.strip() == "Rs. 500"


def test_tc08_tc09_product_search_partitions(driver):
    """Automates TC-08 & TC-09: Valid keyword search vs. non-existent keyword search."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/products")

    search_box = wait.until(EC.visibility_of_element_located((By.ID, "search_product")))
    search_box.clear()
    search_box.send_keys("Tshirt")
    js_click(driver, driver.find_element(By.ID, "submit_search"))

    heading = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".features_items h2.title")))
    assert "SEARCHED PRODUCTS" in heading.text.upper()
    results = driver.find_elements(By.CSS_SELECTOR, ".features_items .productinfo p")
    assert len(results) > 0

    search_box = wait.until(EC.visibility_of_element_located((By.ID, "search_product")))
    search_box.clear()
    search_box.send_keys("xyz999nonexistent")
    js_click(driver, driver.find_element(By.ID, "submit_search"))

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".features_items h2.title")))
    empty_results = driver.find_elements(By.CSS_SELECTOR, ".features_items .productinfo p")
    assert len(empty_results) == 0


@pytest.mark.parametrize("row", load_login_data(), ids=lambda r: r["scenario"])
def test_tc05_login_data_driven_csv(driver, row):
    """Automates TC-05: CSV Data-Driven Login testing across valid & invalid partitions."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/login")

    email_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[data-qa='login-email']")))
    pass_input = driver.find_element(By.CSS_SELECTOR, "input[data-qa='login-password']")
    login_btn = driver.find_element(By.CSS_SELECTOR, "button[data-qa='login-button']")

    email_input.clear()
    email_input.send_keys(row["email"])
    pass_input.clear()
    pass_input.send_keys(row["password"])
    js_click(driver, login_btn)

    if row["expected_result"] == "success":
        logged_in = wait.until(EC.visibility_of_element_located((By.XPATH, "//a[contains(text(), 'Logged in as')]")))
        assert "SQA Test" in logged_in.text
        logout_link = driver.find_element(By.CSS_SELECTOR, "a[href='/logout']")
        js_click(driver, logout_link)
    else:
        error_msg = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//p[contains(text(), 'Your email or password is incorrect!')]"))
        )
        assert error_msg.is_displayed()


def test_tc11_tc13_add_and_remove_cart_item(driver):
    """Automates TC-11 & TC-13: Add product to cart, verify price/total, then remove item."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/product_details/1")

    qty_input = wait.until(EC.visibility_of_element_located((By.ID, "quantity")))
    qty_input.clear()
    qty_input.send_keys("1")

    add_btn = driver.find_element(By.CSS_SELECTOR, "button.cart")
    js_click(driver, add_btn)

    view_cart = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#cartModal a[href='/view_cart']")))
    js_click(driver, view_cart)

    price = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#product-1 .cart_price p"))).text
    qty = driver.find_element(By.CSS_SELECTOR, "#product-1 .cart_quantity button").text
    total = driver.find_element(By.CSS_SELECTOR, "#product-1 .cart_total_price").text

    assert price.strip() == "Rs. 500"
    assert qty.strip() == "1"
    assert total.strip() == "Rs. 500"

    delete_btn = driver.find_element(By.CSS_SELECTOR, "#product-1 a.cart_quantity_delete")
    js_click(driver, delete_btn)

    empty_msg = wait.until(EC.visibility_of_element_located((By.ID, "empty_cart")))
    assert "Cart is empty!" in empty_msg.text


def test_tc12_cart_negative_quantity_boundary(driver):
    """Automates TC-12 (BUG-02): Verifies cart rejects negative product quantities (< 1)."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/product_details/1")

    qty_input = wait.until(EC.visibility_of_element_located((By.ID, "quantity")))
    qty_input.clear()
    qty_input.send_keys("-1")

    add_btn = driver.find_element(By.CSS_SELECTOR, "button.cart")
    js_click(driver, add_btn)

    driver.get(f"{BASE_URL}/view_cart")
    rows = driver.find_elements(By.CSS_SELECTOR, "#product-1 .cart_quantity button")
    if rows:
        cart_qty = int(rows[0].text.strip())
        js_click(driver, driver.find_element(By.CSS_SELECTOR, "#product-1 a.cart_quantity_delete"))
        assert cart_qty >= 1, f"BUG-02 Reproduced: Cart accepted invalid negative quantity ({cart_qty})"


def test_tc16_ui_vs_api_product_consistency(driver):
    """Automates TC-16: Cross-layer check verifying UI product data matches /api/productsList."""
    wait = WebDriverWait(driver, 15)
    driver.get(f"{BASE_URL}/products")

    ui_price = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".productinfo h2"))).text.strip()
    ui_name = driver.find_element(By.CSS_SELECTOR, ".productinfo p").text.strip()

    api_resp = requests.get(f"{BASE_URL}/api/productsList", timeout=15).json()
    first_product = api_resp["products"][0]

    assert ui_name == first_product["name"]
    assert ui_price == first_product["price"]
