import re
from html import unescape

import pandas as pd

# ---------- 1) قراءة الداتا ----------
df = pd.read_json("data/raw_news.json", convert_dates=False)
print("عدد الصفوف الخام:", len(df))

# ---------- 2) شيل المكرر ----------
df = df.drop_duplicates(subset="url")
print("بعد شيل المكرر:", len(df))


# ---------- 3) دالة تنضيف النص ----------
def clean_text(text):
    if pd.isna(text):
        return ""
    text = unescape(text)                  # &amp; ← &
    text = re.sub(r"<[^>]+>", " ", text)   # شيل أي <tag>
    text = re.sub(r"\s+", " ", text)       # مسافات كتير ← مسافة واحدة
    return text.strip()                    # شيل المسافات من الأطراف


df["title"] = df["title"].apply(clean_text)
df["content"] = df["content"].apply(clean_text)

# ---------- 4) توحيد التاريخ ----------
df["published_at"] = pd.to_datetime(
    df["published_at"], errors="coerce", format="mixed"
)

# ---------- 5) شيل الصفوف الناقصة أو الغلط ----------
df = df[df["title"] != ""]
df = df[df["content"] != ""]
df = df.dropna(subset=["published_at"])
print("بعد التنضيف النهائي:", len(df))

# ---------- 6) احفظ النتيجة ----------
df.to_csv("data/clean_news.csv", index=False, encoding="utf-8-sig")
print(df)