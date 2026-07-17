import json, os, datetime

class AfyaPulse:
    def __init__(self, data_file="afya_pulse.json"):
        self.file = data_file
        if not os.path.exists(self.file):
            with open(self.file, 'w') as f:
                json.dump({}, f)

    def add_steps(self, steps):
        today = str(datetime.date.today())
        with open(self.file, 'r') as f:
            data = json.load(f)
        data[today] = steps
        with open(self.file, 'w') as f:
            json.dump(data, f)

    def check_decline(self):
        with open(self.file, 'r') as f:
            data = json.load(f)
        dates = sorted(data.keys())
        if len(dates) < 7:
            return "not_enough_data"
        recent = [data[d] for d in dates[-7:]]
        avg = sum(recent) / 7
        if recent[-1] < avg * 0.6:
            return "declining"
        return "stable"

    def get_trend(self):
        return self.check_decline()