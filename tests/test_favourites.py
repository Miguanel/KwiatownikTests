# tests/test_favourites.py

import allure
import pytest
from selenium.webdriver.support.wait import WebDriverWait

from pages.main_page import MainPage
from pages.favourites_page import FavouritesPage
from pages.plant_page import PlantPage


@pytest.mark.favourites
@allure.feature("Ulubione – dodawanie, usuwanie, weryfikacja")
def test_add_and_remove_from_favourites_and_garden(driver, base_url):
    """Dodanie rośliny do ulubionych i ogrodu, weryfikacja obecności oraz usuwanie."""
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)
    plant_page = PlantPage(driver, base_url)

    # Weź dowolną roślinę z listy
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin do testu!"
    plant = plant_names[0]

    # Dodaj do ulubionych i ogrodu
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(
        lambda d: FavouritesPage(driver, base_url).is_in_favourites(plant)
    )
    main.toggle_garden(plant)

    # Przejdź do ulubionych
    fav.open()
    assert fav.is_in_favourites(plant), f"Roślina '{plant}' nie pojawiła się w ulubionych"
    assert fav.is_in_garden(plant), f"Roślina '{plant}' nie pojawiła się w ogrodzie"

    # Przejdź na stronę rośliny z ulubionych
    fav.go_to_plant_from_favourites(plant)
    assert plant.lower() in plant_page.get_plant_name().lower(), f"Nie udało się przejść do strony rośliny '{plant}'"
    driver.back()

    # Przejdź na stronę rośliny z ogrodu
    fav.go_to_plant_from_garden(plant)
    assert plant.lower() in plant_page.get_plant_name().lower(), f"Nie udało się przejść do strony rośliny '{plant}' z ogrodu"
    driver.back()

    # Usuń roślinę z ulubionych i ogrodu
    fav.remove_from_favourites(plant)
    fav.remove_from_garden(plant)
    assert not fav.is_in_favourites(plant), f"Roślina '{plant}' nie została usunięta z ulubionych"
    assert not fav.is_in_garden(plant), f"Roślina '{plant}' nie została usunięta z ogrodu"


@allure.feature("Ulubione – pusta lista i komunikaty")
def test_empty_favourites_and_garden(driver, base_url):
    """Weryfikacja komunikatów dla pustych list ulubionych i ogrodu."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    favs = fav.get_favourites()
    garden = fav.get_garden()
    # Usuń wszystko (na wszelki wypadek)
    for f in favs:
        fav.remove_from_favourites(f["name"])
    for g in garden:
        fav.remove_from_garden(g["name"])
    # Odśwież stronę
    fav.open()
    assert len(fav.get_favourites()) == 0, "Lista ulubionych powinna być pusta!"
    assert len(fav.get_garden()) == 0, "Lista ogrodu powinna być pusta!"


@allure.feature("Ulubione – integralność kalendarza")
def test_calendar_html_integrity(driver, base_url):
    """Sprawdź, czy na stronie ulubionych znajduje się tabela kalendarza oraz legenda."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    calendar_html = fav.get_calendar_html()
    garden_calendar_html = fav.get_garden_calendar_html()
    legend = fav.get_calendar_legend()
    assert "<table" in calendar_html, "Nie znaleziono tabeli kalendarza w sekcji ulubionych"
    assert "<table" in garden_calendar_html, "Nie znaleziono tabeli kalendarza w sekcji ogrodu"
    assert "Legenda" in legend, "Nie znaleziono legendy kalendarza"


@allure.feature("Ulubione – spójność danych po zmianach")
def test_favourites_garden_state_after_reload(driver, base_url):
    """Po odświeżeniu strony ulubione/ogród pozostają zachowane."""
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)

    main.open()
    plant_names = main.get_all_plant_names()
    plant = plant_names[0]
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(
        lambda d: FavouritesPage(driver, base_url).is_in_favourites(plant)
    )
    main.toggle_garden(plant)

    fav.open()
    assert fav.is_in_favourites(plant), "Roślina nie zapisała się w ulubionych"
    assert fav.is_in_garden(plant), "Roślina nie zapisała się w ogrodzie"
    # Odśwież
    driver.refresh()
    fav.open()
    assert fav.is_in_favourites(plant), "Roślina zniknęła z ulubionych po odświeżeniu"
    assert fav.is_in_garden(plant), "Roślina zniknęła z ogrodu po odświeżeniu"
    # Sprzątanie
    fav.remove_from_favourites(plant)
    fav.remove_from_garden(plant)


@pytest.mark.favourites
@allure.feature("Ulubione – dodawanie, usuwanie, weryfikacja")
def test_add_and_remove_from_favourites_and_garden(driver, base_url):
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
    # Usuwanie
    fav.remove_from_favourites(plant)
    WebDriverWait(driver, 8).until(lambda d: not fav.is_in_favourites(plant))
    fav.remove_from_garden(plant)
    WebDriverWait(driver, 8).until(lambda d: not fav.is_in_garden(plant))
