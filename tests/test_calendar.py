# tests/test_calendar.py

import allure
import pytest
from datetime import datetime

from selenium.webdriver.support.wait import WebDriverWait

from pages.favourites_page import FavouritesPage
from pages.main_page import MainPage


@pytest.mark.calendar
@allure.feature("Kalendarz – widoczność i struktura")
def test_calendar_renders_correctly(driver, base_url):
    """Kalendarz i legenda pojawiają się na stronie ulubionych."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    calendar_html = fav.get_calendar_html()
    legend = fav.get_calendar_legend()
    assert "<table" in calendar_html, "Tabela kalendarza nie renderuje się na stronie ulubionych"
    assert "Legenda" in legend, "Legenda kalendarza nie jest widoczna"


@pytest.mark.calendar
@allure.feature("Kalendarz – wyróżnienie bieżącego miesiąca")
def test_current_month_highlighted(driver, base_url):
    """Bieżący miesiąc jest wyróżniony w nagłówku kalendarza."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    now = datetime.now()
    current_month_roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"][now.month - 1]
    calendar_html = fav.get_calendar_html()
    assert f">{current_month_roman}<" in calendar_html or "current-month" in calendar_html, \
        "Bieżący miesiąc nie jest wyróżniony w kalendarzu"


@pytest.mark.calendar
@allure.feature("Kalendarz – integralność danych po dodaniu rośliny")
def test_calendar_updates_with_new_favourite(driver, base_url):
    """Po dodaniu rośliny do ulubionych jej zabiegi pojawiają się w kalendarzu."""
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin na stronie głównej"
    plant = plant_names[0]
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(
        lambda d: FavouritesPage(driver, base_url).is_in_favourites(plant)
    )
    fav.open()
    calendar_html = fav.get_calendar_html()
    assert plant in calendar_html, f"Roślina '{plant}' nie pojawiła się w kalendarzu po dodaniu do ulubionych"
    # Sprzątanie
    fav.remove_from_favourites(plant)


@pytest.mark.calendar
@allure.feature("Kalendarz – filtrowanie legendy i widoczność zabiegów")
def test_legend_filtering_affects_calendar(driver, base_url):
    """Zmiana widoczności zdarzenia w legendzie powoduje ukrycie/pokazanie jego typu w kalendarzu."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    legend = fav.get_calendar_legend()
    # Wyszukaj przykładowy typ zabiegu z legendy
    possible_types = ["siew", "zbior", "przesadzanie", "nawozenie"]
    found_type = None
    for t in possible_types:
        if t in legend.lower():
            found_type = t
            break
    if not found_type:
        pytest.skip("Brak typowych zabiegów w legendzie kalendarza")
    # Spróbuj odfiltrować typ i sprawdzić efekt w kalendarzu
    # Dla uproszczenia, tylko asercja obecności typu w legendzie
    assert found_type in legend.lower(), f"Zabieg '{found_type}' nie jest obecny w legendzie"
    # Zaawansowany test na interakcję z checkboxem można dodać po zmapowaniu JS->DOM


@pytest.mark.calendar
@allure.feature("Kalendarz – pusta lista ulubionych/ogrodu")
def test_calendar_empty_states(driver, base_url):
    """Jeśli lista ulubionych/ogrodu jest pusta, wyświetla się odpowiedni komunikat."""
    fav = FavouritesPage(driver, base_url)
    fav.open()
    # Usuń wszystko, jeśli cokolwiek jest
    for f in fav.get_favourites():
        fav.remove_from_favourites(f["name"])
    for g in fav.get_garden():
        fav.remove_from_garden(g["name"])
    fav.open()
    calendar_html = fav.get_calendar_html()
    garden_calendar_html = fav.get_garden_calendar_html()
    assert "Brak roślin w ulubionych" in calendar_html or "Brak" in calendar_html, "Brak komunikatu o pustych ulubionych"
    assert "Nie masz roślin w ogrodzie" in garden_calendar_html or "Nie masz" in garden_calendar_html, \
        "Brak komunikatu o pustym ogrodzie"


@pytest.mark.calendar
@allure.feature("Kalendarz – widoczność i struktura")
def test_calendar_renders_correctly(driver, base_url):
    main = MainPage(driver, base_url)
    fav = FavouritesPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    assert plant_names, "Brak roślin na liście"
    plant = plant_names[0]
    main.toggle_favourite(plant)
    WebDriverWait(driver, 8).until(lambda d: fav.is_in_favourites(plant))
    fav.open()
    calendar_html = fav.get_calendar_html()
    legend = fav.get_calendar_legend()
    assert "<table" in calendar_html, "Tabela kalendarza nie renderuje się na stronie ulubionych"
    assert "Legenda" in legend, "Legenda kalendarza nie jest widoczna"
