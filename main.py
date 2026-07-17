from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
import datetime, csv, os, json, random, threading

from hope_for_tomorrow import HopeForTomorrow, contains_crisis
from afya_pulse import AfyaPulse
from tuko_points import TukoPoints
from dashboard import DashboardScreen
from config import *
from admin import AdminScreen
from email_alerts import send_crisis_alert, send_email
from satellite import fetch_nasa_rain_temp, food_stress_index
from email_reader import AfyaEmailReader
from research_data import ResearchDataScreen
from settings_screen import SettingsScreen

# ----- Language Manager (unchanged) -----
class Lang:
    current = "sw"
    strings = {
        "sw": {
            "app_title": "TUKO PAMOJA\nSio wewe peke yako. Tuko pamoja. 💙",
            "checkin_btn": "Jisikiaje Leo?",
            "wall_btn": "Ukuta wa Matumaini",
            "dashboard_btn": "Dashibodi",
            "games_btn": "Michezo ya Utulivu",
            "afya_btn": "Afya Pulse",
            "donate_btn": "Changia",
            "admin_btn": "Msimamizi",
            "about_btn": "Kuhusu",
            "settings_btn": "Mipangilio",
            "research_btn": "Data ya Utafiti",
            "breathe_btn": "Zoezi la Kupumua",
            "mood_prompt": "Je, unajisikiaje leo? (1-5)",
            "cause_label": "Chanzo (chagua):",
            "cause_hunger": "Njaa",
            "cause_school": "Ada",
            "cause_medical": "Matibabu",
            "cause_climate": "Hali ya hewa",
            "cause_family": "Familia",
            "cause_job": "Kazi",
            "location_hint": "Eneo lako (mfano: Kigumo)",
            "journal_hint": "Andika chochote (si lazima)...",
            "submit_btn": "Wasilisha",
            "wall_title": "Ukuta wa Matumaini",
            "post_hint": "Andika ujumbe wa kutia moyo...",
            "post_btn": "Chapisha",
            "like_btn": "Penda",
            "afya_status": "Hali ya Afya Pulse: ",
            "share_research": "Shiriki kwa Utafiti",
            "share_success": "Asante! Data yako (bila jina) imetumwa.",
            "share_consent": "Data inayotumwa: tarehe, eneo la jumla (si GPS), na hali ya mwendo wako. Hakuna jina au namba.",
            "precaution_declining": "Mwendo wako umepungua. Jaribu kutembea kidogo, fanya zoezi la kupumua, au zungumza na mtu unayemwamini. Unaweza pia kujichunguza kwa kufanya check‑in.",
            "precaution_stable": "Mwendo wako ni sawa. Endelea na tabia njema! Jarida la shukrani linaweza kuongeza furaha yako zaidi.",
            "donate_text": "Tuma M-Pesa kwa 0748203553\nSamuel Kiragu Kamau",
            "about_text": "Tuko Pamoja v1.0\nFounder & Developer: Samuel Kiragu Kamau\nCo-Founder: Margaret Maina\n\nTunashukuru kwa kuwa nasi.",
            "points_earned": "+5 Tuko Points",
            "points_already": "(Check-in points already awarded today)",
            "crisis_alert": "🚨 Tafadhali piga 1190 sasa. Uko salama nasi.",
            "distress_msg": "Tumesikia uzito wako. Chagua msaada hapa chini.",
            "thank_you": "Asante kwa kujali afya yako."
        },
        "en": {
            "app_title": "TUKO PAMOJA\nYou are not alone. We are together. 💙",
            "checkin_btn": "How are you feeling?",
            "wall_btn": "Hope Wall",
            "dashboard_btn": "Dashboard",
            "games_btn": "Calming Games",
            "afya_btn": "Afya Pulse",
            "donate_btn": "Donate",
            "admin_btn": "Admin",
            "about_btn": "About",
            "settings_btn": "Settings",
            "research_btn": "Research Data",
            "breathe_btn": "Breathing Exercise",
            "mood_prompt": "How are you feeling today? (1-5)",
            "cause_label": "Root cause (select):",
            "cause_hunger": "Hunger",
            "cause_school": "School fees",
            "cause_medical": "Medical",
            "cause_climate": "Climate",
            "cause_family": "Family",
            "cause_job": "Job loss",
            "location_hint": "Your area (e.g., Kigumo)",
            "journal_hint": "Write anything (optional)...",
            "submit_btn": "Submit",
            "wall_title": "Hope Wall",
            "post_hint": "Write an encouraging message...",
            "post_btn": "Post",
            "like_btn": "Like",
            "afya_status": "Afya Pulse Status: ",
            "share_research": "Share for Research",
            "share_success": "Thank you! Your anonymous data has been sent.",
            "share_consent": "Data sent: date, general area, and movement trend. No name or number.",
            "precaution_declining": "Your movement has decreased. Try a short walk, do a breathing exercise, or talk to someone you trust. You can also do a check‑in to explore how you feel.",
            "precaution_stable": "Your movement is stable. Keep up the good habits! A gratitude journal can boost your mood even more.",
            "donate_text": "Send M-Pesa to 0748203553\nSamuel Kiragu Kamau",
            "about_text": "Tuko Pamoja v1.0\nFounder & Developer: Samuel Kiragu Kamau\nCo-Founder: Margaret Maina\n\nThank you for being with us.",
            "points_earned": "+10 Tuko Points",
            "points_already": "(Check-in points already awarded today)",
            "crisis_alert": "🚨 Please call 1190 now. You are safe with us.",
            "distress_msg": "We hear your pain. Choose help below.",
            "thank_you": "Thank you for caring for your health."
        }
    }

    @classmethod
    def get(cls, key):
        return cls.strings[cls.current].get(key, key)

# ----- Ward → Coordinates + Geohash (unchanged) -----
WARD_COORDS = {
    "kigumo": (-0.8167, 36.9333), "githumu": (-0.8500, 36.9000),
    "kangari": (-0.7950, 36.9450), "muthithi": (-0.8250, 36.9200),
    "kandara": (-0.9000, 37.0167), "gakurwe": (-0.8900, 37.0050),
    "kinyona": (-0.9150, 37.0250), "muranga town": (-0.7167, 37.1500),
    "mukuyu": (-0.7250, 37.1350), "mbiri": (-0.7350, 37.1200),
    "gatanga": (-0.9667, 36.9167), "kihumbuini": (-0.9550, 36.9250),
    "samuru": (-0.9750, 36.9050), "maragua": (-0.7833, 37.1333),
    "ichagaki": (-0.7900, 37.1200), "kamahuha": (-0.7750, 37.1450),
}

def ward_to_coords(ward_name):
    key = ward_name.lower().strip()
    return WARD_COORDS.get(key, (None, None))

BASE32 = '0123456789bcdefghjkmnpqrstuvwxyz'
def encode_geohash(lat, lon, precision=5):
    lat_range = (-90.0, 90.0); lon_range = (-180.0, 180.0)
    geohash = []; bit = 0; ch = 0; even_bit = True
    while len(geohash) < precision:
        if even_bit:
            mid = (lon_range[0] + lon_range[1]) / 2
            if lon > mid:
                ch |= (1 << (4 - bit)); lon_range = (mid, lon_range[1])
            else:
                lon_range = (lon_range[0], mid)
        else:
            mid = (lat_range[0] + lat_range[1]) / 2
            if lat > mid:
                ch |= (1 << (4 - bit)); lat_range = (mid, lat_range[1])
            else:
                lat_range = (lat_range[0], mid)
        even_bit = not even_bit; bit += 1
        if bit == 5:
            geohash.append(BASE32[ch]); bit = 0; ch = 0
    return ''.join(geohash)

# ----- Hope Wall (unchanged) -----
class HopeWallScreen(Screen):
    def on_enter(self): self.display_posts()
    def display_posts(self):
        self.ids.posts_container.clear_widgets()
        try:
            with open("hope_wall.json", "r", encoding="utf-8") as f: wall = json.load(f)
        except: wall = []
        if not wall:
            self.ids.posts_container.add_widget(Label(text="Hakuna machapisho bado / No posts yet."))
            return
        for i, post in enumerate(wall[-20:]):
            box = BoxLayout(orientation='vertical', size_hint_y=None, height=80)
            box.add_widget(Label(text=f"{post['alias']} ({post['date']}): {post['message'][:100]}"))
            btn = Button(text=f"{Lang.get('like_btn')} ({post.get('likes',0)})", size_hint_y=None, height=30)
            btn.bind(on_release=lambda x, idx=i: self.like_post(idx))
            box.add_widget(btn)
            self.ids.posts_container.add_widget(box)
    def add_post(self):
        alias = self.ids.post_alias.text.strip() or "Mwanajamii"
        message = self.ids.post_message.text.strip()
        if not message: return
        try:
            with open("hope_wall.json", "r", encoding="utf-8") as f: wall = json.load(f)
        except: wall = []
        wall.append({"alias":alias,"date":str(datetime.date.today()),"time":datetime.datetime.now().strftime("%H:%M"),"message":message,"likes":0})
        with open("hope_wall.json", "w", encoding="utf-8") as f: json.dump(wall, f, ensure_ascii=False, indent=2)
        self.ids.post_alias.text = ""; self.ids.post_message.text = ""
        self.display_posts()
        today = str(datetime.date.today())
        pts = TukoPoints(); pts.add_points(f"wall_{today}", POINTS_PER_WALL_POST)
    def like_post(self, idx):
        try:
            with open("hope_wall.json", "r", encoding="utf-8") as f: wall = json.load(f)
            if 0 <= idx < len(wall): wall[idx]['likes'] = wall[idx].get('likes',0)+1
            with open("hope_wall.json", "w", encoding="utf-8") as f: json.dump(wall, f, ensure_ascii=False, indent=2)
        except: pass
        self.display_posts()

# ----- Check‑In Screen (unchanged) -----
class CheckInScreen(Screen):
    mood_value = StringProperty("3")
    result_text = StringProperty("")
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ai = HopeForTomorrow("hope_for_tomorrow.tflite", "vocab.txt")
        self.afya = AfyaPulse()
        self.points = TukoPoints()
    def submit_checkin(self):
        mood = int(self.ids.mood_slider.value)
        causes = []
        if self.ids.cause_hunger.active: causes.append("Njaa")
        if self.ids.cause_school.active: causes.append("Ada")
        if self.ids.cause_medical.active: causes.append("Matibabu")
        if self.ids.cause_climate.active: causes.append("Hali ya hewa")
        if self.ids.cause_family.active: causes.append("Familia")
        if self.ids.cause_job.active: causes.append("Kazi")
        journal = self.ids.journal_input.text.strip()
        ai_label = "neutral"
        if journal: ai_label, _ = self.ai.predict(journal)
        if journal and contains_crisis(journal):
            self.result_text = Lang.get("crisis_alert")
        elif ai_label in ("low", "climate_distress"):
            self.result_text = Lang.get("distress_msg")
        else:
            self.result_text = Lang.get("thank_you")
        location_name = self.ids.location_input.text.strip()
        lat, lon = ward_to_coords(location_name)
        geohash = encode_geohash(lat, lon, 5) if lat else "unknown"
        today = str(datetime.date.today())
        if self.points.add_points(f"checkin_{today}", POINTS_PER_CHECKIN):
            self.result_text += "\n" + Lang.get("points_earned")
        else:
            self.result_text += "\n" + Lang.get("points_already")
        file_exists = os.path.isfile("tuko_pamoja_data.csv")
        with open("tuko_pamoja_data.csv", 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["Tarehe","Mood","Chanzo","Sentiment","Muda","Geohash","Eneo","Lat","Lon"])
            writer.writerow([today, mood, "|".join(causes), ai_label,
                             datetime.datetime.now().strftime("%H:%M"),
                             geohash, location_name, lat, lon])
        self.ids.mood_label.text = f"Mood: {mood}/5"
        self.ids.result_label.text = self.result_text
        # Background satellite check if hunger reported
        if "Njaa" in causes and lat and lon:
            threading.Thread(target=self._check_hunger_crisis, args=(geohash, location_name, lat, lon), daemon=True).start()
    def _check_hunger_crisis(self, geohash, location_name, lat, lon):
        hunger_count = 0
        cutoff = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
        if os.path.exists("tuko_pamoja_data.csv"):
            with open("tuko_pamoja_data.csv", 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("Tarehe", "") >= cutoff and row.get("Geohash", "") == geohash and "Njaa" in row.get("Chanzo", ""):
                        hunger_count += 1
        if hunger_count < 15: return
        try: rain, temp, _ = fetch_nasa_rain_temp(lat, lon, days=30)
        except: rain, temp = 0, 25
        index = food_stress_index(rain, temp, hunger_count)
        if index >= 70:
            try: send_crisis_alert(location_name, hunger_count, index, rain)
            except: pass

# ----- Stress‑Relieving Games (unchanged) -----
class ThoughtSorterScreen(Screen):
    thoughts = [
        ("Nahisi kukata tamaa","Una nguvu zaidi unavyofikiri"),
        ("Sijui nifanye nini","Hatua moja baada ya nyingine"),
        ("Nina wasiwasi","Pumua kwa utulivu"),
        ("Nimechoka","Pumzika, jipa nafasi"),
        ("Nina huzuni","Hisia hizi zitapita"),
        ("I feel hopeless","You are stronger than you know"),
        ("I am so tired","Rest is productive too"),
        ("Nothing makes sense","Clarity comes after calm")
    ]
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_negative = ""; self.current_positive = ""
    def new_thought(self):
        neg, pos = random.choice(self.thoughts)
        self.current_negative = neg; self.current_positive = pos
        self.ids.negative_label.text = f'"{neg}"'
        self.ids.positive_label.text = ""
    def release_thought(self):
        self.ids.positive_label.text = f'"{self.current_positive}"'
        self.ids.positive_label.color = (0.2,0.7,0.2,1)
    def on_enter(self): self.new_thought()

class BreathingFlowerScreen(Screen):
    phase = 0; counter = 4; event = None
    flower_stages = ["🌱","🌿","🌼","🌸","🌺"]
    def start_exercise(self):
        self.phase = 0; self.counter = 4
        self.ids.breath_instruction.text = "Vuta hewa..."
        self.ids.flower_label.text = "🌱"
        self.event = Clock.schedule_interval(self.update_breath, 1)
    def update_breath(self, dt):
        if self.counter > 0:
            self.counter -= 1
            if self.phase == 0:
                stage = min(int((4-self.counter)/4*4),4)
                self.ids.flower_label.text = self.flower_stages[stage]
                self.ids.breath_instruction.text = f"Vuta... ({self.counter})"
            elif self.phase == 1:
                self.ids.flower_label.text = "🌸"
                self.ids.breath_instruction.text = f"Shikilia... ({self.counter})"
            elif self.phase == 2:
                stage = min(int(self.counter/6*4),4)
                self.ids.flower_label.text = self.flower_stages[4-stage]
                self.ids.breath_instruction.text = f"Toa... ({self.counter})"
        else:
            if self.phase == 0: self.phase = 1; self.counter = 4
            elif self.phase == 1: self.phase = 2; self.counter = 6
            else:
                self.event.cancel()
                self.ids.breath_instruction.text = "Umefanikiwa! / Completed!"
                self.ids.flower_label.text = "💙"

class GamesMenuScreen(Screen): pass

# ----- Afya Pulse Screen (with precautions) -----
class AfyaPulseScreen(Screen):
    status_text = StringProperty("")
    share_result = StringProperty("")
    def on_enter(self):
        afya = AfyaPulse()
        trend = afya.get_trend()
        if trend == "not_enough_data":
            self.status_text = Lang.get("afya_status") + "Inahitaji siku 7 za data / Needs 7 days of data."
            self.ids.share_btn.disabled = True
        else:
            self.status_text = Lang.get("afya_status") + trend.capitalize()
            self.ids.share_btn.disabled = False
        self.share_result = ""
        self.show_history()
    def share_for_research(self):
        geohash = "unknown"; area = "unknown"
        if os.path.exists("tuko_pamoja_data.csv"):
            with open("tuko_pamoja_data.csv", "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                if len(rows) > 1:
                    last_row = rows[-1]
                    if len(last_row) >= 7:
                        geohash = last_row[5]; area = last_row[6]
        afya = AfyaPulse()
        trend = afya.get_trend()
        if trend == "not_enough_data":
            self.share_result = "Hakuna data ya kutosha. / Not enough data."
            return
        today = str(datetime.date.today())
        record = {"date": today, "geohash": geohash, "area": area, "trend": trend}
        # Save locally
        history = []
        if os.path.exists("afya_research.json"):
            with open("afya_research.json", "r", encoding="utf-8") as f:
                try: history = json.load(f)
                except: pass
        history.append(record)
        with open("afya_research.json", "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        # Send email (still works)
        subject = "Afya Pulse Research Data"
        body = f"Date: {today}\nGeohash: {geohash}\nArea: {area}\nTrend: {trend}\n\n--- Tuko Pamoja Research ---"
        try: send_email(subject, body, ["kiragukamau2004@gmail.com"])
        except: pass
        self.share_result = Lang.get("share_success")
        # Show precautions popup
        if trend == "declining":
            msg = Lang.get("precaution_declining")
        else:
            msg = Lang.get("precaution_stable")
        popup = Popup(title="Ushauri / Advice", content=Label(text=msg, halign='center'), size_hint=(0.8, 0.4))
        popup.open()
        self.show_history()
    def show_history(self):
        history = []
        if os.path.exists("afya_research.json"):
            with open("afya_research.json", "r", encoding="utf-8") as f:
                try: history = json.load(f)
                except: pass
        history.reverse()
        container = self.ids.history_container
        container.clear_widgets()
        if not history:
            container.add_widget(Label(text="Hakuna data iliyoshirikiwa bado / No shared data yet."))
            return
        for rec in history[-20:]:
            line = f"{rec['date']} - {rec['area']}: {rec['trend']}"
            container.add_widget(Label(text=line, size_hint_y=None, height=30))

# ----- Main Menu & Other Screens -----
class MainMenuScreen(Screen):
    def toggle_language(self):
        Lang.current = "en" if Lang.current == "sw" else "sw"
        self.manager.current = 'main'

class DonateScreen(Screen): pass
class AboutScreen(Screen): pass

# ----- Screen Manager -----
sm = ScreenManager()
sm.add_widget(MainMenuScreen(name='main'))
sm.add_widget(CheckInScreen(name='checkin'))
sm.add_widget(HopeWallScreen(name='wall'))
sm.add_widget(DashboardScreen(name='dashboard'))
sm.add_widget(GamesMenuScreen(name='games_menu'))
sm.add_widget(ThoughtSorterScreen(name='thought_sorter'))
sm.add_widget(BreathingFlowerScreen(name='breathing_flower'))
sm.add_widget(AfyaPulseScreen(name='afya'))
sm.add_widget(DonateScreen(name='donate'))
sm.add_widget(AdminScreen(name='admin'))
sm.add_widget(AboutScreen(name='about'))
sm.add_widget(SettingsScreen(name='settings'))
sm.add_widget(ResearchDataScreen(name='research'))

Builder.load_file("tukopamoja.kv")

class TukoPamojaApp(App):
    def build(self):
        self.title = "Tuko Pamoja"
        return sm

if __name__ == "__main__":
    TukoPamojaApp().run()