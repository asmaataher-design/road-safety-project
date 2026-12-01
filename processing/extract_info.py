import re

import pandas as pd

# ---------- 1) قواميس الكلمات ----------
# الشكل: "الاسم بالإنجليزي": ["كلمات عربي تدل عليه"]

ACCIDENT_TYPES = {
    "collision": ["تصادم", "اصطدم", "تصادمت"],
    "rollover": ["انقلاب", "انقلبت", "انقلب"],
    "fire": ["حريق", "نشب", "انفجار", "اشتعال"],
    "run_over": ["دهس", "دهست"],
}

ROADS = {
    "Ring Road": ["الدائري"],
    "Regional Ring Road": ["الاقليمي"],
    "Corniche": ["الكورنيش"],
}

AREAS = {
    "Warraq": ["الوراق"],
    "Moneeb": ["المنيب"],
    "Giza": ["الجيزة"],
    "Shubra": ["شبرا"],
}

TIME_OF_DAY = {
    "morning": ["صباح"],
    "afternoon": ["ظهر", "عصر"],
    "evening": ["مساء"],
    "night": ["ليل", "فجر"],
}


# ---------- 2) توحيد الحروف العربية ----------
def normalize(text):
    """يوحّد أشكال الحروف عشان المطابقة متفوّتش حاجة."""
    text = re.sub("[أإآ]", "ا", text)   # أ إ آ  ←  ا
    text = text.replace("ى", "ي")        # ى  ←  ي
    text = text.replace("ة", "ه")        # ة  ←  ه
    return text


# ---------- 3) دالة البحث ----------
def find_match(text, dictionary):
    """بترجع أول اسم من القاموس لقت كلمة من كلماته في النص."""
    text = normalize(text)
    for label, keywords in dictionary.items():
        for word in keywords:
            if normalize(word) in text:
                return label
    return "unknown"


# ---------- 4) قراءة الداتا النضيفة ----------
df = pd.read_csv("data/clean_news.csv", encoding="utf-8-sig")

# ندمج العنوان مع المحتوى في نص واحد نبحث فيه
df["full_text"] = df["title"].fillna("") + " " + df["content"].fillna("")

# ---------- 5) استخراج المعلومات ----------
df["accident_type"] = df["full_text"].apply(lambda t: find_match(t, ACCIDENT_TYPES))
df["road"] = df["full_text"].apply(lambda t: find_match(t, ROADS))
df["area"] = df["full_text"].apply(lambda t: find_match(t, AREAS))
df["time_of_day"] = df["full_text"].apply(lambda t: find_match(t, TIME_OF_DAY))

# ---------- 6) إحصائية سريعة ----------
total = len(df)
unknown_type = (df["accident_type"] == "unknown").sum()
print("Total rows:", total)
print("Unknown accident type:", unknown_type)

# ---------- 7) احفظي النتيجة ----------
result = df[["url", "published_at", "accident_type", "road", "area", "time_of_day"]]
result.to_csv("data/accidents_extracted.csv", index=False, encoding="utf-8-sig")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)
print(result)