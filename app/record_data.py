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

    def __init__(self, folder_location: str, file_name: str):
        self.folder_location = folder_location
        self.file_name = file_name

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


    def save_csv(self, data):
        """
        Collect all data and convert to csv files.
        """
        # Create folder by date or use existing folder
        if not os.path.exists(self.folder_location):
            os.makedirs(self.folder_location)

        data_location = {
            self.file_name: data
        }

        # Iterate through data and save into csv
        for file_name, data in data_location.items():
            df = pd.DataFrame(data)
            df.to_csv(f'{self.folder_location}/{file_name}', index=False)

    def save_to_sheet(self):

        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
        client = gspread.authorize(creds)

        # Load data from csv
        data_list = pd.read_csv(f'{self.folder_location}/{self.file_name}')
        rows_to_save = []
        for entry in data_list.to_dict('records'):
            rows_to_save.append([entry["Title"], entry["Page number"]])

        sheet = client.open("bot-data-serie").sheet1

        # Insert headers if sheet is empty
        if not sheet.acell('A1').value:
            sheet.insert_row(["Title", "Page number"], 1)

        sheet.append_rows(rows_to_save)
