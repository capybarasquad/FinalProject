import json
import os

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")

DEFAULT_DATA = {
    "best_food": 0,  
    "best_time": 0,   
}


def load_data():
    data = DEFAULT_DATA.copy()
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        if isinstance(loaded, dict):
            data.update({k: loaded[k] for k in DEFAULT_DATA if k in loaded})
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass
    return data


def save_data(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except OSError:
        pass


def update_record(food, time):
    data = load_data()
    changed = False

    if food > data["best_food"]:
        data["best_food"] = food
        changed = True
    if time > data["best_time"]:
        data["best_time"] = time
        changed = True

    if changed:
        save_data(data)
    return data