from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy_garden.mapview import MapView, MapMarker
import csv, os

class DashboardScreen(Screen):
    def on_enter(self):
        # Remove old markers to avoid duplicates
        self.ids.map_view.remove_all_markers()
        self.display_stats()
        self.load_markers()

    def display_stats(self):
        self.ids.stats_container.clear_widgets()
        if not os.path.exists("tuko_pamoja_data.csv"):
            self.ids.stats_container.add_widget(Label(text="No data yet."))
            return

        with open("tuko_pamoja_data.csv", 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        total = len(rows)
        if total == 0:
            self.ids.stats_container.add_widget(Label(text="No reports yet."))
            return

        moods = [int(r['Mood']) for r in rows if r.get('Mood','').isdigit()]
        avg_mood = sum(moods)/len(moods) if moods else 0
        causes = {}
        for r in rows:
            for cause in r.get('Chanzo','').split('|'):
                cause = cause.strip()
                if cause:
                    causes[cause] = causes.get(cause, 0) + 1
        top_cause = max(causes, key=causes.get) if causes else "N/A"

        box = BoxLayout(orientation='vertical', spacing=5)
        box.add_widget(Label(text=f"[b]Tuko Pamoja Dashboard[/b]", markup=True, font_size='20sp'))
        box.add_widget(Label(text=f"Total Reports: {total}"))
        box.add_widget(Label(text=f"Average Mood: {avg_mood:.1f}/5"))
        box.add_widget(Label(text=f"Top Cause: {top_cause} ({causes.get(top_cause,0)} reports)"))
        box.add_widget(Label(text="Subscribed Counties: Murang'a (active), Nairobi, Kiambu"))
        self.ids.stats_container.add_widget(box)

    def load_markers(self):
        if not os.path.exists("tuko_pamoja_data.csv"):
            return

        with open("tuko_pamoja_data.csv", 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    lat = float(row.get("Lat", ""))
                    lon = float(row.get("Lon", ""))
                except:
                    continue
                mood = int(row.get("Mood", 3))
                # Color based on mood
                if mood <= 2:
                    color = (1, 0, 0, 1)        # red
                elif mood == 3:
                    color = (1, 0.65, 0, 1)     # orange
                else:
                    color = (0, 1, 0, 1)        # green
                marker = MapMarker(lat=lat, lon=lon, color=color)
                self.ids.map_view.add_marker(marker)