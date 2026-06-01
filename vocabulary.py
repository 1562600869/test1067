import random
from datetime import date, timedelta

from storage import (
    add_word,
    find_word_by_spanish,
    get_due_words,
    get_words_by_type,
    count_total,
    count_by_type,
    count_due_today,
    update_word,
    get_words,
)


VALID_TYPES = ["名词", "动词", "形容词", "副词", "其他"]
VALID_GENDERS = ["阴", "阳", "无"]
REVIEW_DAYS = {1: 7, 2: 3, 3: 1}


def validate_gender_for_type(gender, word_type):
    if word_type in ["动词", "副词", "其他"]:
        if gender != "无":
            return False, f"{word_type}的性别必须是'无'"
    else:
        if gender not in ["阴", "阳"]:
            return False, f"{word_type}的性别必须是'阴'或'阳'"
    return True, ""


def add_new_word(spanish, chinese, gender, word_type):
    if word_type not in VALID_TYPES:
        return False, f"词性必须是: {', '.join(VALID_TYPES)}"

    if gender not in VALID_GENDERS:
        return False, f"性别必须是: {', '.join(VALID_GENDERS)}"

    valid, msg = validate_gender_for_type(gender, word_type)
    if not valid:
        return False, msg

    index, existing = find_word_by_spanish(spanish)
    if existing:
        return False, f"单词 '{spanish}' 已存在"

    today = date.today().isoformat()
    word_data = {
        "spanish": spanish,
        "chinese": chinese,
        "gender": gender,
        "type": word_type,
        "next_review_date": today,
        "review_count": 0,
        "created_at": today,
    }

    add_word(word_data)
    return True, f"已添加: {spanish} - {chinese}"


def get_words_for_review(count=5):
    due_words = get_due_words()
    if not due_words:
        return []
    if len(due_words) <= count:
        return due_words
    return random.sample(due_words, count)


def update_review(word_spanish, rating):
    if rating not in REVIEW_DAYS:
        return False, "评分必须是 1(容易)、2(一般) 或 3(困难)"

    days = REVIEW_DAYS[rating]
    next_date = date.today() + timedelta(days=days)

    index, word = find_word_by_spanish(word_spanish)
    if not word:
        return False, f"找不到单词 '{word_spanish}'"

    word["next_review_date"] = next_date.isoformat()
    word["review_count"] = word.get("review_count", 0) + 1
    update_word(index, word)

    return True, f"下次复习日期: {next_date.isoformat()}"


def list_words_by_type(word_type):
    if word_type and word_type not in VALID_TYPES:
        return None, f"词性必须是: {', '.join(VALID_TYPES)}"

    if word_type:
        words = get_words_by_type(word_type)
    else:
        words = get_words()

    sorted_words = sorted(words, key=lambda w: w["next_review_date"])
    return sorted_words, None


def get_statistics():
    return {
        "total": count_total(),
        "by_type": count_by_type(),
        "due_today": count_due_today(),
    }


def get_due_today_count():
    return count_due_today()
