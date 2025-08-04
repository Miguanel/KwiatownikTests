# Kwiatownik Automated Test Suite

## Setup
1. Upewnij się, że Kwiatownik działa na http://localhost:5000.
2. Zainstaluj zależności: `pip install -r requirements.txt`
3. Uruchom testy: `pytest`
4. Raport Allure: `allure serve allure-results`

## Struktura
- pages/ – Page Object Model
- tests/ – testy tematyczne
- utils/ – narzędzia pomocnicze

## Dobre praktyki
- Przed każdym testem localStorage jest czyszczone
- Każdy test posiada krok po kroku opis w raporcie Allure
- Testy są odporne na drobne zmiany w UI (np. poprzez solidne selektory)
