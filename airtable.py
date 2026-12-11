import time
import pyautogui
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from variables import AIRTABLE_FORM_URL

class AirtableAutomation:

    def __init__(self):

        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.wait = WebDriverWait(
            self.driver,
            10
        )

    def open_form(self):

        self.driver.get(
            AIRTABLE_FORM_URL
        )

    def fill_first_last_name(
        self,
        first_name,
        last_name
    ):

        textareas = self.driver.find_elements(
            By.TAG_NAME,
            "textarea"
        )

        textareas[0].clear()
        textareas[0].send_keys(first_name)

        textareas[2].clear()
        textareas[2].send_keys(last_name)


    def select_gender(self, gender):

        combos = self.driver.find_elements(
            By.XPATH,
            "//*[@role='combobox']"
        )

        combos[0].click()

        time.sleep(1)

        option = self.driver.find_element(
            By.XPATH,
            f"//*[normalize-space()='{gender}']"
        )

        option.click()

    def fill_date_of_birth(self, date_of_birth):

        inputs = self.driver.find_elements(
            By.TAG_NAME,
            "input"
        )

        try:
            formatted_date = date_of_birth.strftime(
                "%d/%m/%Y"
            )
        except Exception:
            formatted_date = str(date_of_birth)

        inputs[0].clear()

        inputs[0].send_keys(
            formatted_date
        )

    def fill_start_date(self, start_date):

        inputs = self.driver.find_elements(
            By.TAG_NAME,
            "input"
        )

        try:
            formatted_date = start_date.strftime(
                "%d/%m/%Y"
            )
        except Exception:
            formatted_date = str(start_date)

        inputs[1].click()

        inputs[1].send_keys(
            Keys.CONTROL + "a"
        )

        inputs[1].send_keys(
            Keys.BACKSPACE
        )

        inputs[1].send_keys(
            formatted_date
        )

    def select_country(self, country):

        try:

            button = self.driver.find_element(
                By.XPATH,
                "//button[contains(@aria-label,'Add country')]"
            )

            button.click()

            time.sleep(1)

            active = self.driver.switch_to.active_element

            active.send_keys(country)

            time.sleep(1)

            active.send_keys(Keys.ENTER)

        except Exception:

            raise Exception(
                f"Country not found:\n{country}"
            )

    def select_project(self, project):

        try:

            project = project.replace(
                "HEL",
                "HEL "
            )

            button = self.driver.find_element(
                By.XPATH,
                "//button[contains(@aria-label,'Add project')]"
            )

            button.click()

            time.sleep(1)

            active = self.driver.switch_to.active_element

            active.send_keys(project)

            time.sleep(1)

            active.send_keys(Keys.ENTER)

        except Exception:

            raise Exception(
                f"Project not found:\n{project}"
            )

    def select_job_title(self, job_title):

        try:

            button = self.driver.find_element(
                By.XPATH,
                "//button[contains(@aria-label,'Add job')]"
            )

            button.click()

            time.sleep(1)

            active = self.driver.switch_to.active_element

            active.send_keys(job_title)

            time.sleep(2)

            active.send_keys(Keys.ENTER)

            time.sleep(1)

        except Exception:

            raise Exception(
                f"Job Title not found:\n{job_title}"
            )

    def select_employment_type(self, employment_type):

        try:

            fields = self.driver.find_elements(
                By.XPATH,
                "//*[@role='combobox']"
            )

            fields[1].click()

            time.sleep(1)

            option = self.driver.find_element(
                By.XPATH,
                f"//*[normalize-space()='{employment_type}']"
            )

            option.click()

        except Exception:

            raise Exception(
                f"Employment Type not found:\n{employment_type}"
            )

    def upload_gov_id(self, file_path):

        gov_box = self.driver.find_element(
            By.XPATH,
            "//*[contains(text(),'Drop files here')]"
        )

        gov_box.click()

        time.sleep(1)

        browse = self.driver.find_element(
            By.XPATH,
            "//*[contains(text(),'browse files')]"
        )

        browse.click()

        time.sleep(1)

        pyautogui.write(
            file_path
        )

        time.sleep(1)

        pyautogui.press("enter")

        time.sleep(2)

        upload_button = self.driver.find_element(
            By.XPATH,
            "//*[contains(text(),'Upload 1 file')]"
        )

        upload_button.click()

        time.sleep(1)

    def submit_form(self):

        submit_button = self.driver.find_element(
            By.XPATH,
            "//button[contains(.,'Submit')]"
        )

        submit_button.click()

        time.sleep(5)

    def submit_another_response(self):

        time.sleep(2)

        button = self.wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    "//*[contains(., 'Submit another response')]"
                )
            )
        )

        button.click()




