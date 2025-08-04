from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import allure

from pages.base_page import BasePage


class CalendarPage(BasePage):
    URL_PATH = "/ulubione"  # lub "/ogrod" – zależnie od użycia

    # Lokatory (lepiej trzymać je jawnie, by łatwo refaktorować)
    CALENDAR_TABLE = (By.CSS_SELECTOR, "table.calendar-table")
    CALENDAR_ROWS = (By.CSS_SELECTOR, "table.calendar-table tr:not(.kalendarz-naglowek)")
    MONTH_HEADER = (By.CSS_SELECTOR, "table.calendar-table th")
    PLANT_NAME_CELL = (By.CSS_SELECTOR, ".calendar-table tr td:first-child")
    ACTIVE_CELL = (By.CSS_SELECTOR, "td.aktywny")
    CURRENT_MONTH_CELL = (By.CSS_SELECTOR, "th.calendar-month-current, td.current")
    LEGEND_PANEL = (By.ID, "calendar-legend")
    LEGEND_ITEM = (By.CSS_SELECTOR, ".legend-item input[type='checkbox']")

    def __init__(self, driver: WebDriver, base_url: str):
        super().__init__(driver)
        self.base_url = base_url
        # self.driver = driver

    @allure.step("Przejście do strony kalendarza")
    def open(self):
        self.driver.get(self.base_url + self.URL_PATH)
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of_element_located(self.CALENDAR_TABLE)
        )

    @allure.step("Zwracanie nazw wszystkich roślin w kalendarzu")
    def get_all_plant_names(self):
        # Pobierz wszystkie komórki z nazwami roślin
        return [el.text.strip() for el in self.driver.find_elements(*self.PLANT_NAME_CELL)]

    @allure.step("Sprawdzanie, czy dany zabieg widoczny jest w legendzie")
    def is_event_type_in_legend(self, event_type: str) -> bool:
        legend = self.driver.find_element(*self.LEGEND_PANEL)
        return event_type.lower() in legend.text.lower()

    @allure.step("Kliknięcie checkboxa legendy o nazwie: {event_type}")
    def toggle_legend_event(self, event_type: str):
        # Znajdź checkbox legendy po labelu
        legend_panel = self.driver.find_element(*self.LEGEND_PANEL)
        all_labels = legend_panel.find_elements(By.CSS_SELECTOR, "label.legend-item")
        for label in all_labels:
            if event_type.lower() in label.text.lower():
                checkbox = label.find_element(By.CSS_SELECTOR, "input[type='checkbox']")
                checkbox.click()
                return
        raise AssertionError(f"Checkbox dla zdarzenia '{event_type}' nie został znaleziony!")

    @allure.step("Zwróć zaznaczone zdarzenia w legendzie")
    def get_checked_legend_events(self):
        checkboxes = self.driver.find_elements(*self.LEGEND_ITEM)
        return [
            cb.find_element(By.XPATH, "./following-sibling::*[1]").text.strip()
            for cb in checkboxes if cb.is_selected()
        ]

    @allure.step("Zwróć liczbę aktywnych komórek dla danej rośliny")
    def get_active_months_for_plant(self, plant_name: str):
        rows = self.driver.find_elements(*self.CALENDAR_ROWS)
        for row in rows:
            if plant_name.strip().lower() in row.text.lower():
                cells = row.find_elements(By.CSS_SELECTOR, "td.aktywny")
                return [cell.text.strip() for cell in cells]
        raise AssertionError(f"Nie znaleziono rośliny '{plant_name}' w kalendarzu")

    @allure.step("Czy miesiąc {month_number} jest aktualnie wyróżniony?")
    def is_month_highlighted(self, month_number: int) -> bool:
        # Wyróżniony miesiąc ma klasę .calendar-month-current lub .current
        # Nagłówek
        headers = self.driver.find_elements(*self.MONTH_HEADER)
        if month_number - 1 < len(headers):
            return "calendar-month-current" in headers[month_number - 1].get_attribute("class")
        return False

    @allure.step("Pobierz wszystkie aktywne miesiące dla wszystkich roślin")
    def get_full_calendar_state(self):
        data = {}
        rows = self.driver.find_elements(*self.CALENDAR_ROWS)
        for row in rows:
            plant = row.find_element(By.CSS_SELECTOR, "td:first-child").text.strip()
            active_months = [
                i + 1 for i, cell in enumerate(row.find_elements(By.CSS_SELECTOR, "td"))
                if "aktywny" in cell.get_attribute("class")
            ]
            data[plant] = active_months
        return data

    @allure.step("Scroll do sekcji kalendarza na stronie (jeśli istnieje)")
    def scroll_to_calendar(self):
        table = self.driver.find_element(*self.CALENDAR_TABLE)
        self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", table)

    # Przykład walidacji integracyjnej – możesz wywołać to w teście:
    @allure.step("Sprawdź, czy każda roślina ma co najmniej jeden aktywny miesiąc w kalendarzu")
    def assert_plants_have_active_month(self):
        rows = self.driver.find_elements(*self.CALENDAR_ROWS)
        for row in rows:
            name = row.find_element(By.CSS_SELECTOR, "td:first-child").text
            active_cells = row.find_elements(By.CSS_SELECTOR, "td.aktywny")
            assert len(active_cells) > 0, f"Roślina '{name}' nie ma żadnych aktywnych miesięcy!"
