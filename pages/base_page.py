# pages/base_page.py

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import selenium.common.exceptions as sel_ex
import allure

DEFAULT_TIMEOUT = 8


class BasePage:
    """Bazowa klasa Page Objectów dla Kwiatownika – zawiera wspólne narzędzia dla każdej strony."""

    def __init__(self, driver):
        self.driver = driver

    def find(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Czeka na obecność pojedynczego elementu na stronie."""
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, locator))
            )
        except sel_ex.TimeoutException:
            self._attach_screenshot(f"find_{locator}")
            raise AssertionError(f"Nie znaleziono elementu: {by}={locator}")

    def finds(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Czeka na obecność wszystkich elementów na stronie (lista)."""
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located((by, locator))
            )
        except sel_ex.TimeoutException:
            self._attach_screenshot(f"finds_{locator}")
            raise AssertionError(f"Nie znaleziono elementów: {by}={locator}")

    def click(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Czeka na element i klika go."""
        el = self.find(by, locator, timeout)
        try:
            el.click()
        except Exception as e:
            self._attach_screenshot(f"click_fail_{locator}")
            raise AssertionError(f"Kliknięcie nie powiodło się: {by}={locator}\n{str(e)}")
        return el

    def type(self, by, locator, text, timeout=DEFAULT_TIMEOUT):
        """Wpisuje tekst do pola input (z czyszczeniem)."""
        el = self.find(by, locator, timeout)
        el.clear()
        el.send_keys(text)
        return el

    def get_text(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Zwraca tekst elementu."""
        el = self.find(by, locator, timeout)
        return el.text

    def wait_visible(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Czeka na widoczność elementu (nie tylko obecność w DOM)."""
        try:
            return WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((by, locator))
            )
        except sel_ex.TimeoutException:
            self._attach_screenshot(f"wait_visible_{locator}")
            raise AssertionError(f"Element niewidoczny: {by}={locator}")

    def wait_invisible(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Czeka aż element zniknie ze strony."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located((by, locator))
            )
        except sel_ex.TimeoutException:
            self._attach_screenshot(f"wait_invisible_{locator}")
            raise AssertionError(f"Element nie zniknął: {by}={locator}")

    def is_displayed(self, by, locator, timeout=DEFAULT_TIMEOUT):
        """Sprawdza, czy element jest widoczny na stronie."""
        try:
            el = self.wait_visible(by, locator, timeout)
            return el.is_displayed()
        except Exception:
            return False

    def scroll_to(self, by, locator):
        """Scrolluje do elementu."""
        el = self.find(by, locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        return el

    def execute_js(self, script, *args):
        """Wykonuje dowolny skrypt JS."""
        return self.driver.execute_script(script, *args)

    def refresh(self):
        """Odświeża stronę."""
        self.driver.refresh()

    def go_to(self, url):
        """Przechodzi pod wskazany adres (pełny lub względny)."""
        self.driver.get(url)

    def get_url(self):
        """Zwraca aktualny adres URL."""
        return self.driver.current_url

    def _attach_screenshot(self, name="screenshot"):
        """Załącza screenshot do raportu Allure."""
        png = self.driver.get_screenshot_as_png()
        allure.attach(png, name=name, attachment_type=allure.attachment_type.PNG)
