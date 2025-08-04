# pages/main_page.py

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import allure

from pages.base_page import BasePage


class MainPage(BasePage):
    URL_PATH = "/"  # Strona główna spisu treści

    # Lokatory – główne elementy strony głównej Kwiatownika
    LOGO = (By.CSS_SELECTOR, ".logo img")
    NAV_BAR = (By.CSS_SELECTOR, ".main-navbar")
    NAV_LINKS = (By.CSS_SELECTOR, ".main-navbar a")
    SEARCH_INPUT = (By.ID, "tree-search")
    TREE_SEGMENTS = (By.CSS_SELECTOR, ".tree-segment")
    GROUP_HEADERS = (By.CSS_SELECTOR, ".group-header")
    PLANT_ROWS = (By.CSS_SELECTOR, ".tree-gatunek")
    PLANT_LINKS = (By.CSS_SELECTOR, ".tree-breadcrumb-main")
    PLANT_THUMBS = (By.CSS_SELECTOR, ".plant-thumb-list")
    FAV_BTNS = (By.CSS_SELECTOR, ".fav-btn")
    GARDEN_BTNS = (By.CSS_SELECTOR, ".garden-btn")

    def __init__(self, driver: WebDriver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url

    @allure.step("Otwieram stronę główną Kwiatownika")
    def open(self):
        self.driver.get(self.base_url + self.URL_PATH)
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.LOGO)
        )

    @allure.step("Sprawdzam obecność logo")
    def is_logo_displayed(self):
        return self.driver.find_element(*self.LOGO).is_displayed()

    @allure.step("Klikam link nawigacyjny: {link_text}")
    def click_nav_link(self, link_text: str):
        links = self.driver.find_elements(*self.NAV_LINKS)
        for link in links:
            if link_text.lower() in link.text.lower():
                link.click()
                return
        raise AssertionError(f"Nie znaleziono linku nawigacyjnego o nazwie: {link_text}")

    @allure.step("Wpisuję frazę do wyszukiwarki: {query}")
    def search(self, query: str):
        input_box = self.driver.find_element(*self.SEARCH_INPUT)
        input_box.clear()
        input_box.send_keys(query)
        input_box.submit()

    @allure.step("Zwracam wszystkie segmenty drzewa spisu treści")
    def get_tree_segments(self):
        return self.driver.find_elements(*self.TREE_SEGMENTS)

    @allure.step("Pobieram nazwy grup sekcji")
    def get_group_headers(self):
        return [el.text.strip() for el in self.driver.find_elements(*self.GROUP_HEADERS)]

    @allure.step("Zwracam listę wszystkich roślin na stronie głównej")
    def get_all_plant_names(self):
        rows = self.driver.find_elements(*self.PLANT_ROWS)
        out = []
        for row in rows:
            try:
                plant = row.find_element(By.CSS_SELECTOR, ".tree-breadcrumb-main").text.strip()
                out.append(plant)
            except Exception:
                continue
        return out

    @allure.step("Klikam na roślinę o nazwie: {plant_name}")
    def go_to_plant(self, plant_name: str):
        links = self.driver.find_elements(*self.PLANT_LINKS)
        for link in links:
            if plant_name.lower() in link.text.lower():
                link.click()
                return
        raise AssertionError(f"Nie znaleziono rośliny '{plant_name}' na stronie głównej.")

    @allure.step("Klikam w przycisk ulubionych przy roślinie: {plant_name}")
    def toggle_favourite(self, plant_name):
        btn = self.driver.find_element(By.CSS_SELECTOR, f"[data-plant*='{plant_name}'].fav-btn")
        # Czekaj aż button będzie aktywny (opacity == 1)
        WebDriverWait(self.driver, 8).until(
            lambda d: btn.value_of_css_property("opacity") == "1"
        )
        btn.click()
    @allure.step("Klikam w przycisk ogrodu przy roślinie: {plant_name}")
    def toggle_garden(self, plant_name: str):
        rows = self.driver.find_elements(*self.PLANT_ROWS)
        for row in rows:
            name = row.find_element(By.CSS_SELECTOR, ".tree-breadcrumb-main").text.strip()
            if plant_name.lower() in name.lower():
                btn = row.find_element(By.CSS_SELECTOR, ".garden-btn")
                btn.click()
                return
        raise AssertionError(f"Nie znaleziono przycisku ogrodu przy roślinie '{plant_name}'.")

    @allure.step("Pobieram wszystkie zdjęcia roślin z listy")
    def get_plant_thumbnails(self):
        return [img.get_attribute("src") for img in self.driver.find_elements(*self.PLANT_THUMBS)]

    @allure.step("Sprawdzam czy segment o nazwie '{segment_name}' istnieje na stronie")
    def is_segment_present(self, segment_name: str):
        segments = self.get_tree_segments()
        for seg in segments:
            if segment_name.lower() in seg.text.lower():
                return True
        return False

    @allure.step("Pobierz liczbę roślin w każdej grupie segmentu")
    def get_group_counts(self):
        segments = self.get_tree_segments()
        out = {}
        for seg in segments:
            header = seg.find_element(By.CSS_SELECTOR, ".tree-segment-title").text.strip()
            count = 0
            try:
                count = int(seg.find_element(By.CSS_SELECTOR, ".tree-group-count").text.strip("[]"))
            except Exception:
                pass
            out[header] = count
        return out


