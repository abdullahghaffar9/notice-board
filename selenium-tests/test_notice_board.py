"""Selenium tests that use the deployed Notice Board like a visitor would."""
import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://notice-web:5000")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    for flag in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage"):
        options.add_argument(flag)
    service = webdriver.ChromeService("/usr/bin/chromedriver")
    browser = webdriver.Chrome(options=options, service=service)
    browser.get(BASE_URL)
    yield browser
    browser.quit()


def post_notice(driver, title, body):
    form = driver.find_element(By.CSS_SELECTOR, "form.new")
    driver.find_element(By.NAME, "title").send_keys(title)
    driver.find_element(By.NAME, "body").send_keys(body)
    driver.find_element(By.ID, "post").click()
    WebDriverWait(driver, 10).until(ec.staleness_of(form))


def titles(driver):
    return [h.text for h in driver.find_elements(By.CSS_SELECTOR, "article h2")]


def test_home_page_loads(driver):
    assert driver.title == "Notice Board"
    assert driver.find_element(By.ID, "post").is_displayed()


def test_notice_is_saved_in_database(driver):
    title = f"Exam {uuid.uuid4().hex[:8]}"
    post_notice(driver, title, "Room 12, 9 am")
    driver.get(BASE_URL)  # a new request reads it back from the database
    assert title in titles(driver)


def test_empty_notice_is_rejected(driver):
    before = titles(driver)
    post_notice(driver, "", "")
    error = driver.find_element(By.CSS_SELECTOR, "[role=alert]").text
    assert "required" in error
    assert titles(driver) == before


def test_notice_can_be_deleted(driver):
    title = f"Old {uuid.uuid4().hex[:8]}"
    post_notice(driver, title, "To be removed")
    button = driver.find_element(By.CSS_SELECTOR, f"[aria-label='Delete {title}']")
    button.click()
    WebDriverWait(driver, 10).until(ec.staleness_of(button))
    assert title not in titles(driver)
