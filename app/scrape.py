
# Basic imports
import tempfile
from bs4 import BeautifulSoup
import time
import re
import traceback
import shutil
import random

# Selenium imports
from selenium import webdriver
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Import classes from folder
from app.record_data import RecordData

#TODO : fix --headless that may cause the issue with docker
class Scrape:

    def __init__(self, website_address: str, folder_location: str, file_name: str):
        self.id = 1
        self.website_address = website_address
        self.folder_location = folder_location
        self.file_name = file_name
        self.data = []

        # Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--headless=chrome")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        # Create a temporary directory for user data
        self.user_data_dir = tempfile.mkdtemp()
        chrome_options.add_argument(f"--user-data-dir={self.user_data_dir}")
        chrome_options.add_argument("--profile-directory=Default")

        service = ChromeService(ChromeDriverManager().install())

        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(10)  # Wait for elements to load

    def summary(self):
        """
        Get the summary of the page before scraping.
        Returns:
            num_restults(int): The number of total info to scrape.
            num_pages(int): The number of pages available for scraping.
        """
         # Initializing web driver
        self.driver.get(self.website_address)
        # Wait for the page to load with delay
        WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Suivant"))
        )

        # Initiate soup
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')

        # Track number of page to scrape
        next_button = soup.find('a', rel='next')
        num_of_pages_max = next_button.find_previous_sibling()
        return num_of_pages_max.text.strip()

    def get_page(self, start_page=1, end_page=None):
        """
        Main function to get the data from the website.
            start_page: The starting page number to scrape from.
            end_page: The ending page number to scrape to.
        """

        #Info to record data
        record = RecordData(self.folder_location, self.file_name)

        for current_page in range(end_page + 1):
            try:

                html = self.driver.page_source
                soup = BeautifulSoup(html, 'html.parser')

                # Get titles of the page
                get_all_titles = soup.find_all('span', class_ = 'top-title')
                for title in get_all_titles:
                    self.data.append({"Title": title.text.strip(), "Page number": current_page +1})

                record.create_log('INFO', f'Page {current_page+1} / {end_page} scraped successfully.')
                record.save_csv(self.data)

                # Wait for the page to load with delay
                WebDriverWait(self.driver, 15).until(
                    EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "Suivant"))
                ).click()

                time.sleep(random.uniform(2, 5))  # Random sleep to mimic human behavior
            except Exception as e:
                print(f"An error occurred on page {current_page}: {e}")
                traceback.print_exc()
                break



        # Clean up temporary user data directory
        shutil.rmtree(self.user_data_dir)
        self.driver.quit()

        # At the end save into Google Sheet
        record.save_to_sheet()
