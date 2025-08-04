# pages/plant_page.py

from selenium.webdriver.common.by import By
from .base_page import BasePage
import allure


class PlantPage(BasePage):
    # Lokatory
    PLANT_NAME = (By.CSS_SELECTOR, ".plant-name")
    FAV_BTN = (By.ID, "fav-main-btn")
    GARDEN_BTN = (By.ID, "garden-main-btn")
    TILE_GRID = (By.CSS_SELECTOR, ".tile-grid")
    SUB_TILE = (By.CSS_SELECTOR, ".sub-tile")
    SECTION = (By.CSS_SELECTOR, "#dynamic-content > div")
    CAROUSEL_IMAGE = (By.ID, "main-image")
    CAROUSEL_LEFT = (By.CSS_SELECTOR, ".carousel-arrow.left")
    CAROUSEL_RIGHT = (By.CSS_SELECTOR, ".carousel-arrow.right")
    THUMBNAILS = (By.CSS_SELECTOR, ".thumbnail-row .thumb")
    RECIPE_CARDS = (By.CSS_SELECTOR, "#przepisy_medyczne details, #przepisy_kulinarne details")
    BIBLIOGRAPHY_LINK = (By.CSS_SELECTOR, ".bibliografia-section a[href*='bibliografia']")

    def __init__(self, driver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url

    # Metody interakcji
    @allure.step("Pobierz nazwę rośliny")
    def get_plant_name(self):
        return self.get_text(*self.PLANT_NAME)

    @allure.step("Dodaj do ulubionych")
    def add_to_favourites(self):
        btn = self.find(*self.FAV_BTN)
        if "Dodaj" in btn.text:
            btn.click()

    @allure.step("Usuń z ulubionych")
    def remove_from_favourites(self):
        btn = self.find(*self.FAV_BTN)
        if "Usuń" in btn.text:
            btn.click()

    @allure.step("Sprawdź, czy roślina jest w ulubionych")
    def is_in_favourites(self):
        btn = self.find(*self.FAV_BTN)
        return "Usuń" in btn.text or "active" in btn.get_attribute("class")

    @allure.step("Dodaj do ogrodu")
    def add_to_garden(self):
        btn = self.find(*self.GARDEN_BTN)
        if "Dodaj" in btn.text:
            btn.click()

    @allure.step("Usuń z ogrodu")
    def remove_from_garden(self):
        btn = self.find(*self.GARDEN_BTN)
        if "Usuń" in btn.text:
            btn.click()

    @allure.step("Sprawdź, czy roślina jest w ogrodzie")
    def is_in_garden(self):
        btn = self.find(*self.GARDEN_BTN)
        return "Usuń" in btn.text or "active" in btn.get_attribute("class")

    @allure.step("Przejdź do sekcji po kliknięciu kafelka: {section_name}")
    def go_to_section(self, section_name):
        subtiles = self.finds(*self.SUB_TILE)
        for tile in subtiles:
            if section_name.lower() in tile.text.lower():
                tile.click()
                return True
        return False

    @allure.step("Pobierz widoczny tekst sekcji dynamicznej")
    def get_dynamic_section_text(self):
        # Zwraca tekst wszystkich widocznych sekcji (po kliknięciu kafelka)
        sections = self.finds(*self.SECTION)
        return [sec.text for sec in sections if sec.is_displayed()]

    @allure.step("Przejdź do kolejnego zdjęcia karuzeli")
    def next_image(self):
        self.click(*self.CAROUSEL_RIGHT)

    @allure.step("Przejdź do poprzedniego zdjęcia karuzeli")
    def prev_image(self):
        self.click(*self.CAROUSEL_LEFT)

    @allure.step("Kliknij miniaturkę o indeksie {index}")
    def select_thumbnail(self, index):
        thumbs = self.finds(*self.THUMBNAILS)
        thumbs[index].click()

    @allure.step("Pobierz URL aktualnego zdjęcia karuzeli")
    def get_current_image_url(self):
        img = self.find(*self.CAROUSEL_IMAGE)
        return img.get_attribute("src")

    @allure.step("Zlicz liczbę przepisów w danej sekcji")
    def count_recipes(self, section_id="przepisy_kulinarne"):
        cards = self.driver.find_elements(By.CSS_SELECTOR, f"#{section_id} details")
        return len(cards)

    @allure.step("Rozwiń przepis o danym tytule")
    def expand_recipe_by_title(self, title, section_id="przepisy_kulinarne"):
        cards = self.driver.find_elements(By.CSS_SELECTOR, f"#{section_id} details")
        for card in cards:
            if title.lower() in card.text.lower():
                summary = card.find_element(By.TAG_NAME, "summary")
                if not card.get_attribute("open"):
                    summary.click()
                return card
        return None

    @allure.step("Kliknij link do pełnej bibliografii")
    def open_bibliography(self):
        self.click(*self.BIBLIOGRAPHY_LINK)
