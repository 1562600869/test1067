import json
import os
from datetime import date


DATA_FILE = os.path.expanduser("~/.spanish_vocab.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"words": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "words" not in data:
                data["words"] = []
            return data
    except (json.JSONDecodeError, IOError):
        return {"words": []}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_words():
    data = load_data()
    return data["words"]


def add_word(word_data):
    data = load_data()
    data["words"].append(word_data)
    save_data(data)


def update_word(word_index, updated_data):
    data = load_data()
    data["words"][word_index].update(updated_data)
    save_data(data)


def find_word_by_spanish(spanish):
    data = load_data()
    for i, word in enumerate(data["words"]):
        if word["spanish"] == spanish:
            return i, word
    return None, None


def get_due_words():
    today = date.today().isoformat()
    words = get_words()
    return [w for w in words if w["next_review_date"] <= today]


def get_words_by_type(word_type):
    words = get_words()
    return [w for w in words if w["type"] == word_type]


def count_by_type():
    words = get_words()
    result = {"名词": 0, "动词": 0, "形容词": 0, "副词": 0, "其他": 0}
    for w in words:
        if w["type"] in result:
            result[w["type"]] += 1
    return result


def count_total():
    return len(get_words())


def count_due_today():
    return len(get_due_words())
