from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
import json, os

ADMIN_PASSWORD = "tuko_admin_2024"
SUBSCRIBERS_FILE = "subscribers.json"

class AdminScreen(Screen):
    def login(self):
        if self.ids.admin_password.text == ADMIN_PASSWORD:
            self.show_panel()
        else:
            popup = Popup(title="Error", content=Label(text="Wrong password"), size_hint=(0.6,0.3))
            popup.open()

    def show_panel(self):
        self.ids.login_box.clear_widgets()
        box = BoxLayout(orientation='vertical')
        box.add_widget(Label(text="Admin Panel"))
        box.add_widget(Button(text="View Subscribers", on_release=self.view_subscribers))
        box.add_widget(Button(text="Add Subscriber", on_release=self.add_subscriber))
        box.add_widget(Button(text="Export Data", on_release=self.export_data))
        box.add_widget(Button(text="Back", on_release=self.go_back))
        self.ids.login_box.add_widget(box)

    def view_subscribers(self, instance):
        if os.path.exists(SUBSCRIBERS_FILE):
            with open(SUBSCRIBERS_FILE) as f:
                subs = json.load(f)
            text = "\n".join(f"{s['org']} – {s['expires']}" for s in subs)
        else:
            text = "No subscribers yet."
        popup = Popup(title="Subscribers", content=Label(text=text), size_hint=(0.7,0.5))
        popup.open()

    def add_subscriber(self, instance):
        layout = BoxLayout(orientation='vertical')
        name_input = TextInput(hint_text="Organization")
        expiry_input = TextInput(hint_text="Expiry (YYYY-MM-DD)")
        layout.add_widget(name_input)
        layout.add_widget(expiry_input)
        btn = Button(text="Save")
        def save(btn):
            subs = []
            if os.path.exists(SUBSCRIBERS_FILE):
                with open(SUBSCRIBERS_FILE) as f:
                    subs = json.load(f)
            subs.append({"org": name_input.text, "expires": expiry_input.text})
            with open(SUBSCRIBERS_FILE, 'w') as f:
                json.dump(subs, f)
            popup.dismiss()
        btn.bind(on_release=save)
        layout.add_widget(btn)
        popup = Popup(title="Add Subscriber", content=layout, size_hint=(0.8,0.4))
        popup.open()

    def export_data(self, instance):
        popup = Popup(title="Export", content=Label(text="Data file: tuko_pamoja_data.csv"), size_hint=(0.6,0.3))
        popup.open()

    def go_back(self, instance):
        self.manager.current = 'main'