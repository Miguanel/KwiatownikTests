# pages/search_page.py

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import allure

from pages.base_page import BasePage


class SearchPage(BasePage):
    URL_PATH = "/szukaj"

    # Lokatory głównych elementów strony wyszukiwarki
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[type='search'], input#search-input")
    RESULT_NAMES = (By.CSS_SELECTOR, ".results-names .plant-name, .results-names .tree-breadcrumb-main")
    RESULT_DETAILS = (By.CSS_SELECTOR, ".results-details .plant-name, .results-details .tree-breadcrumb-main")
    PLANT_LINK = (By.CSS_SELECTOR, "a.tree-breadcrumb-main, a.plant-name")
    NO_RESULTS = (By.CSS_SELECTOR, ".no-results, .results-details > i, .results-names > i")
    RESULT_CARDS = (By.CSS_SELECTOR, ".results-details li, .results-names li")

    def __init__(self, driver: WebDriver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url

    @allure.step("Otwieram stronę wyszukiwarki roślin")
    def open(self):
        self.driver.get(self.base_url + self.URL_PATH)
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.SEARCH_INPUT)
        )

    @allure.step("Wpisuję frazę '{query}' do wyszukiwarki")
    def search_for(self, query: str):
        input_box = self.driver.find_element(*self.SEARCH_INPUT)
        input_box.clear()
        input_box.send_keys(query)
        input_box.submit()
        # Możesz dodać oczekiwanie na wyniki
        WebDriverWait(self.driver, 8).until(
            lambda d: len(d.find_elements(*self.RESULT_CARDS)) > 0 or d.find_elements(*self.NO_RESULTS)
        )

    @allure.step("Pobieram wszystkie nazwy roślin z wyników (nazwa)")
    def get_name_results(self):
        return [el.text.strip() for el in self.driver.find_elements(*self.RESULT_NAMES)]

    @allure.step("Pobieram wszystkie nazwy roślin z wyników (szczegóły)")
    def get_detail_results(self):
        return [el.text.strip() for el in self.driver.find_elements(*self.RESULT_DETAILS)]

    @allure.step("Czy w wynikach znajduje się roślina '{plant_name}'?")
    def is_plant_in_results(self, plant_name: str):
        all_results = self.get_name_results() + self.get_detail_results()
        return any(plant_name.lower() in res.lower() for res in all_results)

    @allure.step("Czy wyświetla się komunikat o braku wyników?")
    def is_no_results(self):
        return any("brak" in el.text.lower() for el in self.driver.find_elements(*self.NO_RESULTS))

    @allure.step("Klikam w roślinę '{plant_name}' w wynikach wyszukiwania")
    def go_to_plant_from_results(self, plant_name: str):
        links = self.driver.find_elements(*self.PLANT_LINK)
        for link in links:
            if plant_name.lower() in link.text.lower():
                link.click()
                return
        raise AssertionError(f"Nie znaleziono linku do rośliny '{plant_name}' w wynikach wyszukiwania.")

    @allure.step("Pobieram wszystkie tytuły wyników (karty)")
    def get_all_result_titles(self):
        return [el.text.strip() for el in self.driver.find_elements(*self.RESULT_CARDS)]

    @allure.step("Czy pole wyszukiwania jest obecne?")
    def is_search_input_present(self):
        try:
            return self.driver.find_element(*self.SEARCH_INPUT).is_displayed()
        except Exception:
            return False

    @allure.step("Pobierz aktualną wartość pola wyszukiwania")
    def get_search_value(self):
        return self.driver.find_element(*self.SEARCH_INPUT).get_attribute("value")
