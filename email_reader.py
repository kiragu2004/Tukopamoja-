import imaplib
import email
import json
import os

CACHE_FILE = "afya_research_cache.json"

class AfyaEmailReader:
    def __init__(self, email_addr, app_password):
        self.email = email_addr
        self.password = app_password

    def fetch_new_records(self):
        try:
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(self.email, self.password)
            mail.select("inbox")
            status, data = mail.search(None, '(UNSEEN SUBJECT "Afya Pulse Research Data")')
            if status != "OK":
                return []
            msg_ids = data[0].split()
            new_records = []
            for msg_id in msg_ids:
                _, msg_data = mail.fetch(msg_id, "(RFC822)")
                raw = email.message_from_bytes(msg_data[0][1])
                body = ""
                if raw.is_multipart():
                    for part in raw.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                            break
                else:
                    body = raw.get_payload(decode=True).decode('utf-8', errors='ignore')
                lines = body.split('\n')
                date_val = geohash = area = trend = ""
                for line in lines:
                    if line.startswith("Date:"): date_val = line[5:].strip()
                    elif line.startswith("Geohash:"): geohash = line[8:].strip()
                    elif line.startswith("Area:"): area = line[5:].strip()
                    elif line.startswith("Trend:"): trend = line[6:].strip()
                if date_val and geohash and area and trend:
                    new_records.append({
                        "date": date_val,
                        "geohash": geohash,
                        "area": area,
                        "trend": trend
                    })
                mail.store(msg_id, '+FLAGS', '\\Seen')
            mail.logout()
            return new_records
        except Exception as e:
            print("Email fetch error:", e)
            return []

    @staticmethod
    def load_cache():
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    @staticmethod
    def update_cache(new_records):
        cache = AfyaEmailReader.load_cache()
        existing = set(tuple(sorted(r.items())) for r in cache)
        for rec in new_records:
            if tuple(sorted(rec.items())) not in existing:
                cache.append(rec)
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
        return cache