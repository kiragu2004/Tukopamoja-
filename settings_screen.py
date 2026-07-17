from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
import json, os

SETTINGS_FILE = "email_settings.json"

class SettingsScreen(Screen):
    def on_enter(self):
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, 'r') as f:
                data = json.load(f)
                self.ids.email_input.text = data.get("email", "")
                self.ids.password_input.text = data.get("password", "")

    def save_credentials(self):
        email = self.ids.email_input.text.strip()
        password = self.ids.password_input.text.strip()
        if not email or not password:
            popup = Popup(title="Error", content=Label(text="Please fill both fields."), size_hint=(0.6, 0.3))
            popup.open()
            return
        with open(SETTINGS_FILE, 'w') as f:
            json.dump({"email": email, "password": password}, f)
        popup = Popup(title="Success", content=Label(text="Credentials saved."), size_hint=(0.6, 0.3))
        popup.open()