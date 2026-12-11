"""JSON storage. Files are created automatically in the  data/  folder next to main.py:
   data/menu.json   data/orders.json   data/users.json"""
import hashlib
import json
import os

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load(name, default):
    try:
        with open(os.path.join(DIR, name + ".json"), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save(name, obj):
    os.makedirs(DIR, exist_ok=True)
    with open(os.path.join(DIR, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()
