# tests/test_recipes.py

import allure
import pytest
from selenium.webdriver.common.by import By

from pages.main_page import MainPage
from pages.plant_page import PlantPage


@pytest.mark.recipes
@allure.feature("Przepisy – sekcja medyczna i kulinarna")
def test_see_medical_recipes(driver, base_url):
    """Weryfikacja wyświetlania sekcji przepisów medycznych dla wybranej rośliny."""
    main = MainPage(driver, base_url)
    main.open()
    # Wybierz pierwszą roślinę z listy, która ma przepisy medyczne
    plant_names = main.get_all_plant_names()
    found = False
    for name in plant_names:
        main.go_to_plant(name)
        plant_page = PlantPage(driver, base_url)
        if plant_page.count_recipes("przepisy_medyczne") > 0:
            found = True
            break
        driver.back()
    assert found, "Nie znaleziono rośliny z przepisami medycznymi"
    count = plant_page.count_recipes("przepisy_medyczne")
    assert count > 0, "Brak przepisów medycznych"
    # Sprawdź tytuły i składniki pierwszych przepisów
    for i in range(min(count, 3)):
        recipe = plant_page.expand_recipe_by_title("", section_id="przepisy_medyczne")  # "" = dowolny
        assert recipe is not None, f"Nie udało się rozwinąć karty przepisu medycznego {i + 1}"
        content = recipe.text
        assert "składnik" in content.lower() or "składniki" in content.lower(), "Brak sekcji składników w przepisie"


@pytest.mark.recipes
@allure.feature("Przepisy – sekcja kulinarna")
def test_see_culinary_recipes(driver, base_url):
    """Weryfikacja wyświetlania sekcji przepisów kulinarnych dla wybranej rośliny."""
    main = MainPage(driver, base_url)
    main.open()
    # Wybierz pierwszą roślinę z przepisami kulinarnymi
    plant_names = main.get_all_plant_names()
    found = False
    for name in plant_names:
        main.go_to_plant(name)
        plant_page = PlantPage(driver, base_url)
        if plant_page.count_recipes("przepisy_kulinarne") > 0:
            found = True
            break
        driver.back()
    assert found, "Nie znaleziono rośliny z przepisami kulinarnymi"
    count = plant_page.count_recipes("przepisy_kulinarne")
    assert count > 0, "Brak przepisów kulinarnych"
    # Sprawdź tytuły i składniki pierwszych przepisów
    for i in range(min(count, 3)):
        recipe = plant_page.expand_recipe_by_title("", section_id="przepisy_kulinarne")
        assert recipe is not None, f"Nie udało się rozwinąć karty przepisu kulinarnego {i + 1}"
        content = recipe.text
        assert "składnik" in content.lower() or "składniki" in content.lower(), "Brak sekcji składników w przepisie"


@pytest.mark.recipes
@allure.feature("Przepisy – integralność i liczba")
def test_recipes_count_matches_badges(driver, base_url):
    """Liczba przepisów zgadza się z badge na kafelku (wizualny licznik)."""
    main = MainPage(driver, base_url)
    main.open()
    # Szukamy pierwszej rośliny z przepisami
    plant_names = main.get_all_plant_names()
    found = False
    for name in plant_names:
        main.go_to_plant(name)
        plant_page = PlantPage(driver, base_url)
        med_count = plant_page.count_recipes("przepisy_medyczne")
        kul_count = plant_page.count_recipes("przepisy_kulinarne")
        if med_count > 0 or kul_count > 0:
            # Pobierz liczby z badge (np. z #count-medyczne i #count-kulinarne)
            badge_medyczne = driver.find_element(By.ID, "count-medyczne").text
            badge_kulinarne = driver.find_element(By.ID, "count-kulinarne").text
            if badge_medyczne.isdigit():
                assert int(badge_medyczne) == med_count, "Liczba przepisów medycznych nie zgadza się z badge"
            if badge_kulinarne.isdigit():
                assert int(badge_kulinarne) == kul_count, "Liczba przepisów kulinarnych nie zgadza się z badge"
            found = True
            break
        driver.back()
    assert found, "Nie znaleziono rośliny z przepisami do sprawdzenia liczników"


@pytest.mark.recipes
@allure.feature("Przepisy – źródła i integralność danych")
def test_recipes_have_sources(driver, base_url):
    """Każdy przepis zawiera pole Źródło z poprawnym odnośnikiem do bibliografii."""
    main = MainPage(driver, base_url)
    main.open()
    # Szukamy pierwszej rośliny z przepisami
    plant_names = main.get_all_plant_names()
    found = False
    for name in plant_names:
        main.go_to_plant(name)
        plant_page = PlantPage(driver, base_url)
        if plant_page.count_recipes("przepisy_medyczne") > 0:
            found = True
            break
        driver.back()
    assert found, "Nie znaleziono rośliny z przepisami medycznymi"
    # Rozwiń każdy przepis i sprawdź, czy ma źródło (lub odnośnik)
    all_recipes = driver.find_elements(By.CSS_SELECTOR, "#przepisy_medyczne details")
    for recipe in all_recipes:
        summary = recipe.find_element(By.TAG_NAME, "summary")
        if not recipe.get_attribute("open"):
            summary.click()
        content = recipe.text
        assert "źródło" in content.lower() or "źródła" in content.lower(), \
            "Przepis nie zawiera sekcji źródła (bibliografia)"


@pytest.mark.recipes
@allure.feature("Przepisy – rozwijanie i zwijanie kart")
def test_recipe_expand_and_collapse(driver, base_url):
    """Rozwijanie i zwijanie kart przepisu działa poprawnie (UI/UX)."""
    main = MainPage(driver, base_url)
    main.open()
    # Szukamy pierwszej rośliny z przepisami medycznymi
    plant_names = main.get_all_plant_names()
    found = False
    for name in plant_names:
        main.go_to_plant(name)
        plant_page = PlantPage(driver, base_url)
        if plant_page.count_recipes("przepisy_medyczne") > 0:
            found = True
            break
        driver.back()
    assert found, "Nie znaleziono rośliny z przepisami"
    all_recipes = driver.find_elements(By.CSS_SELECTOR, "#przepisy_medyczne details")
    if not all_recipes:
        pytest.skip("Brak przepisów do testu UI")
    recipe = all_recipes[0]
    summary = recipe.find_element(By.TAG_NAME, "summary")
    # Początkowo karta zwinięta
    assert not recipe.get_attribute("open"), "Karta przepisu nie jest domyślnie zwinięta"
    summary.click()
    assert recipe.get_attribute("open"), "Karta przepisu nie rozwinęła się po kliknięciu"
    summary.click()
    assert not recipe.get_attribute("open"), "Karta przepisu nie zwinęła się po kliknięciu"
