import json, os, datetime

class TukoPoints:
    def __init__(self, points_file="tuko_points.json"):
        self.file = points_file
        if not os.path.exists(self.file):
            with open(self.file, 'w') as f:
                json.dump({"points": 0, "history": []}, f)

    def _load(self):
        with open(self.file, 'r') as f:
            return json.load(f)

    def _save(self, data):
        with open(self.file, 'w') as f:
            json.dump(data, f)

    def add_points(self, action, amount=5):
        data = self._load()
        if action in data["history"]:
            return False
        data["points"] += amount
        data["history"].append(action)
        if len(data["history"]) > 365:
            data["history"] = data["history"][-365:]
        self._save(data)
        return True

    def get_balance(self):
        return self._load()["points"]

    def redeem(self):
        data = self._load()
        if data["points"] >= 250:
            data["points"] -= 250
            self._save(data)
            return True
        return False

    def can_redeem(self):
        return self._load()["points"] >= 250
        