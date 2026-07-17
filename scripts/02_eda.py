"""
Phase 2 - Exploratory Data Analysis.

Before running any statistical test, LOOK at the data. This script builds
the daily/weekly average rating per app and plots it, so we can sanity
check the shape of the effect before Phase 3 tries to put a number on it.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "reviews.csv"
FIG_DIR = Path(__file__).resolve().parent.parent / "docs" / "figures"
EVENT_DATE = pd.Timestamp("2025-12-26")

APP_COLORS = {
    "zalo": "#d62728",       # red - the treated app
    "telegram": "#1f77b4",   # blue - main control
    "whatsapp": "#7f7f7f",   # gray - beneficiary control
    "viber": "#bcbd22",      # olive - beneficiary control
}


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["review_date"])
    df["review_date"] = df["review_date"].dt.tz_localize(None)
    return df


def weekly_avg_rating(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (app, week): mean rating + review count that week."""
    weekly = (
        df.set_index("review_date")
        .groupby("app")
        .resample("W")["rating"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "avg_rating", "count": "n_reviews"})
    )
    return weekly


def plot_rating_trend(weekly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(10, 6))

    for app_name, color in APP_COLORS.items():
        sub = weekly[weekly["app"] == app_name]
        ax.plot(sub["review_date"], sub["avg_rating"], marker="o", markersize=3,
                label=app_name, color=color)

    ax.axvline(EVENT_DATE, color="black", linestyle="--", linewidth=1)
    ax.text(EVENT_DATE, ax.get_ylim()[1], " ToS mới (26/12/2025)",
            rotation=90, va="top", ha="right", fontsize=8)

    ax.set_title("Rating trung bình theo tuần — trước/sau sự kiện Zalo ToS")
    ax.set_xlabel("Tuần")
    ax.set_ylabel("Rating trung bình (1-5 sao)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out_path = FIG_DIR / "weekly_rating_trend.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def plot_review_volume(weekly: pd.DataFrame) -> Path:
    """Review COUNT is itself a finding (Zalo got flooded with reviews)."""
    fig, ax = plt.subplots(figsize=(10, 6))

    for app_name, color in APP_COLORS.items():
        sub = weekly[weekly["app"] == app_name]
        ax.plot(sub["review_date"], sub["n_reviews"], marker="o", markersize=3,
                label=app_name, color=color)

    ax.axvline(EVENT_DATE, color="black", linestyle="--", linewidth=1)
    ax.set_yscale("log")
    ax.set_title("Số lượng review mỗi tuần (thang log) — cho thấy làn sóng review Zalo")
    ax.set_xlabel("Tuần")
    ax.set_ylabel("Số review/tuần (log scale)")
    ax.legend()
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()

    out_path = FIG_DIR / "weekly_review_volume.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def print_summary(df: pd.DataFrame) -> None:
    summary = (
        df.groupby(["app", "is_post_event"])["rating"]
        .agg(["mean", "count"])
        .round(3)
    )
    print("\nRating trung bình theo app, trước (False) / sau (True) sự kiện:\n")
    print(summary)


def main() -> None:
    df = load_data()
    weekly = weekly_avg_rating(df)

    print_summary(df)

    trend_path = plot_rating_trend(weekly)
    print(f"\nSaved -> {trend_path}")

    volume_path = plot_review_volume(weekly)
    print(f"Saved -> {volume_path}")

    weekly.to_csv(Path(__file__).resolve().parent.parent / "data" / "processed" / "weekly_ratings.csv", index=False)


if __name__ == "__main__":
    main()
