# Basic imports
import os
import datetime
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

class RecordData:
    """"
    Main purpose is to save data collected to a loclal folder.
    """
    date = datetime.date.today().strftime('%d-%m-%Y')
    hour = datetime.datetime.now().strftime('%H:%M:%S')
    full_log_txt = []

    def __init__(self, folder_location: str, ):
        self.folder_location = folder_location

    def create_log(self, status: str, value: str):
        """
        Responsible for creating logs for the bot that describes operations, status, or amount of data.
        The logs are saved in an organized folder along with data collected to get easy tracking performance.
            status: Status of the bot (INFO, ERROR, WARNING).
            value: Value of the data collected or error message.
        """
        # Create readable log
        log_info = f"[{self.date} {self.hour}] {status}: {value}"
        print(log_info)
        # Prepare text to save in file
        self.full_log_txt.append(log_info)

        # Create a log file if exists and update log
        if not os.path.exists(f'{self.folder_location}/logs/'):
            os.makedirs(f'{self.folder_location}/logs/')

        with open(f"{self.folder_location}/logs/bot_operation_{self.date}_{self.hour}.log", "w") as log_file:
            log_file.write("\n".join(self.full_log_txt))

    def save_to_sheet(self,data_list):
        # 1. Setup the connection
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
        client = gspread.authorize(creds)

        # 2. Open the spreadsheet by name (ensure you've shared it with the service account email!)
        sheet = client.open("bot-data-serie").sheet1

        # 3. Append the data
        # data_list should be a list, e.g., ["2026-01-31", "Item Name", 50.00]
        sheet.append_row(data_list)

        print("Data successfully synced to Google Sheets!")
