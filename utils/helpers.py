def clear_local_storage(driver):
    driver.execute_script("window.localStorage.clear();")
