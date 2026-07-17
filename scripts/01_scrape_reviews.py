"""
Phase 1 - Data collection.

Downloads Google Play reviews (Vietnam store) for one "treated" app (Zalo,
which rolled out a controversial new Terms of Service on 2025-12-26) and
three "control" apps that did not have a comparable event in the same
window. We keep a window of DAYS_BEFORE/DAYS_AFTER around the event date so
the diff-in-differences analysis in Phase 3 has a clean before/after split.

Output: one CSV per app in data/raw/, plus a combined data/processed/reviews.csv.
"""

import datetime as dt
import time
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

EVENT_DATE = dt.datetime(2025, 12, 26)
DAYS_BEFORE = 60
DAYS_AFTER = 60
WINDOW_START = EVENT_DATE - dt.timedelta(days=DAYS_BEFORE)
WINDOW_END = EVENT_DATE + dt.timedelta(days=DAYS_AFTER)

APPS = {
    # name -> (Google Play package id, role)
    "zalo": ("com.zing.zalo", "treatment"),
    "telegram": ("org.telegram.messenger", "control"),
    "whatsapp": ("com.whatsapp", "control_beneficiary"),
    "viber": ("com.viber.voip", "control_beneficiary"),
}

LANG, COUNTRY = "vi", "vn"
BATCH_SIZE = 200
MAX_BATCHES = 400  # safety cap so a runaway app can't scrape forever

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


# ---------------------------------------------------------------------------
# Scraping
# ---------------------------------------------------------------------------

def fetch_reviews_in_window(package_name: str) -> list[dict]:
    """Page through NEWEST-first reviews until we've passed WINDOW_START."""
    collected = []
    token = None

    for batch_num in range(MAX_BATCHES):
        batch, token = reviews(
            package_name,
            lang=LANG,
            country=COUNTRY,
            sort=Sort.NEWEST,
            count=BATCH_SIZE,
            continuation_token=token,
        )
        if not batch:
            break

        collected.extend(batch)
        oldest_in_batch = min(r["at"] for r in batch)

        print(
            f"  batch {batch_num + 1}: {len(batch)} reviews, "
            f"oldest so far = {oldest_in_batch.date()}"
        )

        if oldest_in_batch < WINDOW_START or token is None:
            break

        time.sleep(0.5)  # be a polite scraper, not a rate-limit trigger

    return [r for r in collected if WINDOW_START <= r["at"] <= WINDOW_END]


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    all_frames = []

    for app_name, (package, role) in APPS.items():
        print(f"\n=== Scraping {app_name} ({package}) [{role}] ===")
        raw_reviews = fetch_reviews_in_window(package)
        print(f"  -> kept {len(raw_reviews)} reviews inside the window")

        df = pd.DataFrame(raw_reviews)
        df["app"] = app_name
        df["role"] = role

        raw_path = RAW_DIR / f"{app_name}.csv"
        df.to_csv(raw_path, index=False)
        print(f"  saved raw -> {raw_path}")

        all_frames.append(df)

    combined = pd.concat(all_frames, ignore_index=True)

    # Keep only the columns Phase 2/3 actually need; google-play-scraper
    # returns a lot of fields we don't use (userImage, reviewCreatedVersion, ...).
    keep_cols = ["app", "role", "reviewId", "score", "at", "content", "thumbsUpCount"]
    combined = combined[keep_cols].rename(
        columns={
            "reviewId": "review_id",
            "score": "rating",
            "at": "review_date",
            "content": "review_text",
            "thumbsUpCount": "thumbs_up",
        }
    )
    combined["is_post_event"] = combined["review_date"] >= EVENT_DATE

    processed_path = PROCESSED_DIR / "reviews.csv"
    combined.to_csv(processed_path, index=False)
    print(f"\nCombined dataset: {len(combined)} reviews -> {processed_path}")
    print(combined.groupby(["app", "is_post_event"]).size())


if __name__ == "__main__":
    main()
