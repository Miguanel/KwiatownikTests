import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

@pytest.fixture(scope="session")
def base_url():
    return "http://localhost:5000"

@pytest.fixture(scope="session")
def driver():
    from selenium.webdriver.chrome.options import Options
    from selenium import webdriver
    options = Options()
    options.add_argument('--window-size=1400,900')
    # options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()

@pytest.fixture(autouse=True)
def handle_welcome_modal(driver, base_url):
    driver.get(base_url)
    driver.execute_script("window.localStorage.setItem('kwiatownik_greeting', '1.2');")
    driver.refresh()
    # Na wszelki wypadek zamknij X, jeśli modal się pojawił
    try:
        modal = driver.find_element(By.ID, "welcome-modal")
        if modal.is_displayed():
            close_btn = modal.find_element(By.XPATH, ".//button[contains(@onclick, 'welcome-modal')]")
            close_btn.click()
            WebDriverWait(driver, 4).until(lambda d: not modal.is_displayed())
    except Exception:
        pass

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        driver = item.funcargs.get("driver", None)
        if driver:
            try:
                import allure
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name="screenshot",
                    attachment_type=allure.attachment_type.PNG
                )
            except Exception:
                pass
