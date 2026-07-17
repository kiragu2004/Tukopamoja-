from kivy.uix.screenmanager import Screen
from kivy.uix.label import Label
from email_reader import AfyaEmailReader
import json, os

SETTINGS_FILE = "email_settings.json"

def get_saved_credentials():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            data = json.load(f)
            return data.get("email"), data.get("password")
    return None, None

class ResearchDataScreen(Screen):
    def on_enter(self):
        self.display_data()

    def display_data(self):
        self.ids.data_container.clear_widgets()
        cache = AfyaEmailReader.load_cache()
        if not cache:
            self.ids.data_container.add_widget(Label(text="No research data yet.\nTap 'Refresh' to fetch new emails."))
        else:
            for rec in cache:
                line = f"{rec['date']} - {rec['area']}: {rec['trend']}"
                self.ids.data_container.add_widget(Label(text=line, size_hint_y=None, height=30))

    def refresh(self):
        email_addr, password = get_saved_credentials()
        if not email_addr or not password:
            self.ids.data_container.clear_widgets()
            self.ids.data_container.add_widget(Label(text="Please set up email in Settings first."))
            return
        reader = AfyaEmailReader(email_addr, password)
        new = reader.fetch_new_records()
        if new:
            AfyaEmailReader.update_cache(new)
        self.display_data()