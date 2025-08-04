# tests/test_search.py

import allure
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.search_page import SearchPage
from pages.main_page import MainPage
from pages.plant_page import PlantPage


@pytest.mark.search
@allure.feature("Wyszukiwarka roślin")
def test_search_simple_query(driver, base_url):
    """Podstawowy test wyszukiwania rośliny po nazwie zwyczajnej."""
    # Upewnij się, że roślina 'mak polny' istnieje (jeśli nie, dodaj dowolną z listy)
    main = MainPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    # W razie braku danych w ogóle — skip test!
    if not any("mak polny" in pn.lower() for pn in plant_names):
        if not plant_names:
            pytest.skip("Brak roślin w systemie do wyszukania.")
        # Użyj pierwszej dostępnej rośliny do testu
        target_plant = plant_names[0]
        query = target_plant.split()[0]
    else:
        target_plant = "mak polny"
        query = "mak"

    # Przejdź do strony wyszukiwarki i poczekaj na pole input
    search = SearchPage(driver, base_url)
    search.open()
    WebDriverWait(driver, 8).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "input[type='search'], input#search-input"))
    )

    # Wpisz zapytanie i wyślij
    search.search_for(query)

    # Poczekaj na pojawienie się jakichkolwiek wyników lub komunikatu o braku wyników
    WebDriverWait(driver, 8).until(
        lambda d: search.is_plant_in_results(target_plant) or search.is_no_results()
    )

    # Assert na wyniki wyszukiwania
    assert search.is_plant_in_results(target_plant), f"Nie znaleziono '{target_plant}' w wynikach wyszukiwania"
    assert not search.is_no_results(), f"Pojawił się nieoczekiwany komunikat 'brak wyników' dla '{target_plant}'"


@allure.feature("Wyszukiwarka roślin")
def test_search_latin_name(driver, base_url):
    """Test wyszukiwania po nazwie łacińskiej."""
    search = SearchPage(driver, base_url)
    search.open()
    query = "Papaver rhoeas"
    search.search_for(query)
    assert search.is_plant_in_results("mak polny"), "Nie znaleziono 'mak polny' po łacińskiej nazwie"
    assert not search.is_no_results(), "Nieoczekiwany brak wyników dla nazwy łacińskiej"


@allure.feature("Wyszukiwarka roślin")
def test_search_details(driver, base_url):
    """Test wyszukiwania po frazie z opisu lub właściwości."""
    search = SearchPage(driver, base_url)
    search.open()
    # Załóżmy, że słowo 'jadalny' pojawia się w szczegółach jakiejś rośliny
    query = "jadalny"
    search.search_for(query)
    assert search.get_detail_results(), "Brak wyników w szczegółach wyszukiwania dla frazy 'jadalny'"


@allure.feature("Wyszukiwarka roślin")
def test_search_polish_chars(driver, base_url):
    """Test wyszukiwania z polskimi znakami."""
    search = SearchPage(driver, base_url)
    search.open()
    query = "wątpliwy"
    search.search_for(query)
    # Test zalicza się, jeśli nie ma błędu JS/HTTP oraz pole wyszukiwarki przyjmuje polskie znaki
    assert query in search.get_search_value(), "Pole wyszukiwarki nie przyjęło polskich znaków"


@allure.feature("Wyszukiwarka roślin")
def test_search_no_results(driver, base_url):
    """Test scenariusza 'brak wyników'."""
    search = SearchPage(driver, base_url)
    search.open()
    query = "asldkjfasdljkfasdlf"
    search.search_for(query)
    assert search.is_no_results(), "Nie pojawił się komunikat o braku wyników dla losowej frazy"


@allure.feature("Wyszukiwarka roślin")
def test_search_go_to_plant(driver, base_url):
    """Test przejścia do podstrony rośliny z wyników wyszukiwania."""
    search = SearchPage(driver, base_url)
    main = MainPage(driver, base_url)
    plant_page = PlantPage(driver, base_url)

    # Dodaj roślinę jeśli nie istnieje lub wyszukaj ją z listy głównej
    main.open()
    plant_names = main.get_all_plant_names()
    test_plant = None
    for pn in plant_names:
        if "mak" in pn.lower():
            test_plant = pn
            break
    if not test_plant:
        pytest.skip("Brak testowej rośliny 'mak' na liście głównej")
    # Teraz szukamy jej w wyszukiwarce
    search.open()
    search.search_for("mak")
    search.go_to_plant_from_results(test_plant)
    assert test_plant.lower() in plant_page.get_plant_name().lower(), \
        f"Nie otwarto strony rośliny '{test_plant}' z wyników wyszukiwania"


@pytest.mark.search
@allure.feature("Wyszukiwarka roślin")
def test_search_simple_query(driver, base_url):
    main = MainPage(driver, base_url)
    main.open()
    plant_names = main.get_all_plant_names()
    if not plant_names:
        pytest.skip("Brak roślin do wyszukania.")
    target_plant = plant_names[0]
    query = target_plant.split()[0]
    search = SearchPage(driver, base_url)
    search.open()
    search.search_for(query)
    assert search.is_plant_in_results(target_plant), f"Nie znaleziono '{target_plant}' w wynikach"
    assert not search.is_no_results(), f"Pojawił się nieoczekiwany komunikat 'brak wyników'"
