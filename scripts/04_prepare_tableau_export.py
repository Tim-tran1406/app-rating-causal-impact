"""
Phase 4b - Prepare a clean, Tableau-ready export.

Adds two fields Tableau can't easily derive on its own:
  - days_since_event : numeric, for a continuous "days from ToS update" axis
  - complaint_theme  : a simple RULE-BASED keyword tag (not an ML model -
    transparent and easy to defend/explain in an interview, which matters
    more here than squeezing out extra accuracy from a black-box classifier)

Only reviews with rating <= 2 get a theme (that's where the actual
complaint content is; 4-5 star reviews are mostly praise with nothing to
categorize).
"""

import re
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "reviews.csv"
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "tableau_reviews.csv"
EVENT_DATE = pd.Timestamp("2025-12-26")

# Order matters: first matching theme wins for a given review.
THEME_KEYWORDS = [
    ("Ép buộc đồng ý / mất lựa chọn", [
        "ép", "bắt buộc", "buộc phải", "không có lựa chọn", "bat buoc", "ep nguoi",
    ]),
    ("Quyền riêng tư / chia sẻ dữ liệu", [
        "thông tin cá nhân", "dữ liệu", "riêng tư", "chia sẻ thông tin", "quyen rieng tu",
        "thong tin ca nhan", "du lieu",
    ]),
    ("Phí / mất tiền", [
        "phí", "tốn tiền", "mất tiền", "5k", "1k", "phi ", "ton tien", "mat tien",
    ]),
    ("Lỗi kỹ thuật (OTP/đăng nhập/crash)", [
        "otp", "không đăng nhập", "lỗi", "treo máy", "loi ", "khong dang nhap", "crash",
    ]),
]


def tag_theme(text: str) -> str:
    if not isinstance(text, str):
        return "Không phân loại"
    lowered = text.lower()
    for theme, keywords in THEME_KEYWORDS:
        if any(kw in lowered for kw in keywords):
            return theme
    return "Khác / chung chung"


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["review_date"])
    df["review_date"] = df["review_date"].dt.tz_localize(None)

    df["days_since_event"] = (df["review_date"] - EVENT_DATE).dt.days

    is_complaint = df["rating"] <= 2
    df["complaint_theme"] = None
    df.loc[is_complaint, "complaint_theme"] = df.loc[is_complaint, "review_text"].apply(tag_theme)

    df.to_csv(OUT_PATH, index=False)
    print(f"Saved -> {OUT_PATH} ({len(df)} rows)")

    print("\nTheme breakdown (Zalo, post-event, rating<=2 only):")
    zalo_post_complaints = df[
        (df["app"] == "zalo") & (df["is_post_event"]) & (df["rating"] <= 2)
    ]
    print(
        zalo_post_complaints["complaint_theme"]
        .value_counts()
        .rename("n_reviews")
        .to_frame()
        .assign(pct=lambda x: (100 * x["n_reviews"] / x["n_reviews"].sum()).round(1))
    )


if __name__ == "__main__":
    main()
