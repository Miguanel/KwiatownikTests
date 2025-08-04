# tests/test_smoke.py

import allure
import pytest
from selenium.webdriver.support.wait import WebDriverWait

from pages.main_page import MainPage
from pages.favourites_page import FavouritesPage
from pages.calendar_page import CalendarPage
from pages.plant_page import PlantPage
from pages.search_page import SearchPage

# Możesz dodać/zmodyfikować testowane podstrony i ich tytuły
MAIN_PAGES = [
    ("/", "Kwiatownik – Spis treści"),
    ("/ulubione", "Ulubione i ogród"),
    ("/kontakt", "Kontakt"),
    ("/generator_przepisow", "Generator przepisów"),
]


@pytest.mark.smoke
@allure.feature("Smoke Testy – stabilność aplikacji")
def test_all_main_pages_load(driver, base_url):
    """
    Sprawdź, czy wszystkie główne podstrony aplikacji ładują się poprawnie
    i mają oczekiwany tytuł.
    """
    from selenium.webdriver.common.by import By
    for url, expected_title in MAIN_PAGES:
        with allure.step(f"Otwieram stronę: {url}"):
            driver.get(base_url + url)
            # Czekaj na widoczność logo (uniwersalny anchor)
            driver.find_element(By.CSS_SELECTOR, ".logo")
            assert expected_title.lower() in driver.title.lower(), \
                f"Tytuł strony {url} niezgodny: '{driver.title}'"


@allure.feature("Smoke Testy – nawigacja po głównych elementach")
def test_navigation_and_ui(driver, base_url):
    """Sprawdzanie czy można przechodzić po głównych sekcjach, logo, segmentach drzewa itd."""
    main = MainPage(driver, base_url)
    main.open()
    assert main.is_logo_displayed(), "Logo nie jest widoczne na stronie głównej"
    assert main.get_tree_segments(), "Nie znaleziono segmentów drzewa spisu treści"
    # Sprawdź czy jest nawigacja do Ulubionych i Kontakt
    main.click_nav_link("Ulubione")
    assert "ulubione" in driver.current_url
    driver.back()
    main.click_nav_link("Kontakt")
    assert "kontakt" in driver.current_url


@allure.feature("Smoke Testy – ulubione i ogród")
def test_favourites_and_garden(driver, base_url):
    """Dodaj roślinę do ulubionych/ogrodu, sprawdź obecność, usuń."""
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)
    # Weź dowolną roślinę z listy
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin na liście"
    plant = plant_names[0]
    # Dodaj do ulubionych i ogrodu
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(
        lambda d: FavouritesPage(driver, base_url).is_in_favourites(plant)
    )
    main.toggle_garden(plant)
    # Przejdź do ulubionych
    fav.open()
    assert fav.is_in_favourites(plant), f"Roślina '{plant}' nie została dodana do ulubionych"
    assert fav.is_in_garden(plant), f"Roślina '{plant}' nie została dodana do ogrodu"
    # Usuń z ulubionych i ogrodu
    fav.remove_from_favourites(plant)
    fav.remove_from_garden(plant)
    assert not fav.is_in_favourites(plant), f"Roślina '{plant}' nie została usunięta z ulubionych"
    assert not fav.is_in_garden(plant), f"Roślina '{plant}' nie została usunięta z ogrodu"


@allure.feature("Smoke Testy – wyszukiwarka")
def test_search(driver, base_url):
    """Sprawdź, czy wyszukiwarka działa dla przykładowej frazy i wynik jest poprawny."""
    search = SearchPage(driver, base_url)
    search.open()
    query = "mak"
    search.search_for(query)
    assert search.is_plant_in_results("mak"), "Nie znaleziono rośliny 'mak' w wynikach wyszukiwania"
    assert not search.is_no_results(), "Nie powinno być komunikatu o braku wyników dla frazy 'mak'"


@allure.feature("Smoke Testy – strona rośliny")
def test_plant_page_loads(driver, base_url):
    """Sprawdź, czy strona szczegółowa rośliny ładuje się poprawnie."""
    main = MainPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin do testu"
    plant = plant_names[0]
    main.go_to_plant(plant)
    plant_page = PlantPage(driver, base_url)
    with allure.step(f"Sprawdzam tytuł rośliny: {plant}"):
        assert plant.lower() in plant_page.get_plant_name().lower()


@allure.feature("Smoke Testy – kalendarz")
def test_calendar(driver, base_url):
    """Sprawdź, czy na stronie ulubionych wyświetla się kalendarz i są tam dodane rośliny."""
    main = MainPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin w systemie!"
    main.toggle_favourite(plant_names[0])

    fav = FavouritesPage(driver, base_url)
    fav.open()
    calendar_html = fav.get_calendar_html()
    assert "<table" in calendar_html, "Nie znaleziono tabeli kalendarza w ulubionych"


@pytest.mark.smoke
@allure.feature("Smoke Testy – nawigacja po głównych elementach")
def test_navigation_and_ui(driver, base_url):
    main = MainPage(driver, base_url)
    main.open()
    assert main.get_all_plant_names(), "Nie znaleziono segmentów drzewa spisu treści"


@pytest.mark.smoke
@allure.feature("Smoke Testy – ulubione i ogród")
def test_favourites_and_garden(driver, base_url):
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin na liście"
    plant = plant_names[0]
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(lambda d: fav.is_in_favourites(plant))
    main.toggle_garden(plant)
    WebDriverWait(driver, 8).until(lambda d: fav.is_in_garden(plant))
    assert fav.is_in_favourites(plant)
    assert fav.is_in_garden(plant)
