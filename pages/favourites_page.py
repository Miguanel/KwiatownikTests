# pages/favourites_page.py

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import allure

from pages.base_page import BasePage


class FavouritesPage(BasePage):
    URL_PATH = "/ulubione"

    # Lokatory (najważniejsze sekcje i elementy)
    PAGE_HEADER = (By.CSS_SELECTOR, "h2")
    FAV_LIST = (By.ID, "fav-list")
    FAV_ITEMS = (By.CSS_SELECTOR, "#fav-list .fav-li")
    GARDEN_LIST = (By.ID, "garden-list")
    GARDEN_ITEMS = (By.CSS_SELECTOR, "#garden-list .fav-li")
    REMOVE_FAV_BTN = (By.CSS_SELECTOR, ".fav-remove")
    PLANT_LINK = (By.CSS_SELECTOR, ".fav-link")
    PLANT_LATIN = (By.CSS_SELECTOR, ".fav-latin")
    CALENDAR_SECTION = (By.ID, "calendar")
    CALENDAR_GARDEN_SECTION = (By.ID, "calendar-garden")
    LEGEND = (By.ID, "calendar-legend")

    def __init__(self, driver: WebDriver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url

    @allure.step("Otwieram stronę Ulubione/ogród")
    def open(self):
        self.driver.get(self.base_url + self.URL_PATH)
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.FAV_LIST)
        )

    @allure.step("Pobieram listę ulubionych roślin")
    def get_favourites(self):
        favs = self.driver.find_elements(*self.FAV_ITEMS)
        return [{
            "name": fav.find_element(*self.PLANT_LINK).text.strip(),
            "latin": fav.find_element(*self.PLANT_LATIN).text.strip(),
            "element": fav
        } for fav in favs]

    @allure.step("Pobieram listę roślin w ogrodzie")
    def get_garden(self):
        garden = self.driver.find_elements(*self.GARDEN_ITEMS)
        return [{
            "name": g.find_element(*self.PLANT_LINK).text.strip(),
            "latin": g.find_element(*self.PLANT_LATIN).text.strip(),
            "element": g
        } for g in garden]

    @allure.step("Usuwam roślinę '{plant_name}' z ulubionych")
    def remove_from_favourites(self, plant_name: str):
        for fav in self.driver.find_elements(*self.FAV_ITEMS):
            name = fav.find_element(*self.PLANT_LINK).text.strip()
            if plant_name.lower() in name.lower():
                btn = fav.find_element(*self.REMOVE_FAV_BTN)
                btn.click()
                WebDriverWait(self.driver, 5).until(
                    EC.staleness_of(fav)
                )
                return
        raise AssertionError(f"Roślina '{plant_name}' nie została znaleziona na liście ulubionych.")

    @allure.step("Usuwam roślinę '{plant_name}' z ogrodu")
    def remove_from_garden(self, plant_name: str):
        for g in self.driver.find_elements(*self.GARDEN_ITEMS):
            name = g.find_element(*self.PLANT_LINK).text.strip()
            if plant_name.lower() in name.lower():
                btn = g.find_element(*self.REMOVE_FAV_BTN)
                btn.click()
                WebDriverWait(self.driver, 5).until(
                    EC.staleness_of(g)
                )
                return
        raise AssertionError(f"Roślina '{plant_name}' nie została znaleziona na liście ogrodu.")

    @allure.step("Przechodzę do strony rośliny '{plant_name}' z ulubionych")
    def go_to_plant_from_favourites(self, plant_name: str):
        for fav in self.driver.find_elements(*self.FAV_ITEMS):
            name = fav.find_element(*self.PLANT_LINK).text.strip()
            if plant_name.lower() in name.lower():
                fav.find_element(*self.PLANT_LINK).click()
                return
        raise AssertionError(f"Nie znaleziono rośliny '{plant_name}' na liście ulubionych.")

    @allure.step("Przechodzę do strony rośliny '{plant_name}' z ogrodu")
    def go_to_plant_from_garden(self, plant_name: str):
        for g in self.driver.find_elements(*self.GARDEN_ITEMS):
            name = g.find_element(*self.PLANT_LINK).text.strip()
            if plant_name.lower() in name.lower():
                g.find_element(*self.PLANT_LINK).click()
                return
        raise AssertionError(f"Nie znaleziono rośliny '{plant_name}' na liście ogrodu.")

    @allure.step("Pobieram tabelę kalendarza ulubionych")
    def get_calendar_html(self):
        cal = self.driver.find_element(*self.CALENDAR_SECTION)
        return cal.get_attribute("innerHTML")

    @allure.step("Pobieram tabelę kalendarza ogrodu")
    def get_garden_calendar_html(self):
        cal = self.driver.find_element(*self.CALENDAR_GARDEN_SECTION)
        return cal.get_attribute("innerHTML")

    @allure.step("Pobieram legendę kalendarza")
    def get_calendar_legend(self):
        legend = self.driver.find_element(*self.LEGEND)
        return legend.text

    @allure.step("Sprawdzam czy '{plant_name}' znajduje się w ulubionych")
    def is_in_favourites(self, plant_name: str):
        favs = self.get_favourites()
        return any(plant_name.lower() in fav["name"].lower() for fav in favs)

    @allure.step("Sprawdzam czy '{plant_name}' znajduje się w ogrodzie")
    def is_in_garden(self, plant_name: str):
        garden = self.get_garden()
        return any(plant_name.lower() in g["name"].lower() for g in garden)

