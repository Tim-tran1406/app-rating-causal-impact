# App Rating Causal Impact — Zalo's December 2025 ToS Update

Did Zalo's controversial new Terms of Service (forced personal-data
sharing, or account deletion after 45 days — rolled out **2025-12-26**)
actually cause its Google Play rating to drop, or would it have dropped
anyway from general seasonal noise? This project answers that with a
**difference-in-differences** analysis, not just a before/after chart.

## Headline finding

> Zalo's rating fell by an estimated **−1.478 stars** [95% CI: −1.70,
> −1.26], **p = 4.45×10⁻³⁹**, isolated from general market/seasonal
> movement using Telegram as a validated control (parallel-trends check
> passed, p = 0.52).

Full write-up with limitations: [`docs/phase4-business-interpretation.md`](docs/phase4-business-interpretation.md).

![Weekly rating trend](docs/figures/weekly_rating_trend.png)

## Why diff-in-differences, not just "rating went down"

Zalo's own rating dropping isn't proof the ToS change caused it — other
apps could have drifted too from unrelated seasonal effects. This project
scrapes three control apps (Telegram, WhatsApp, Viber) with no comparable
event in the same window, and measures how much MORE Zalo moved than they
did. The methodology is explained end-to-end, in plain language, in
[`docs/`](docs/).

## Method summary

1. **Data** — 59,839 Google Play reviews (Vietnam store), ±60 days around
   the event, for Zalo (treatment) + Telegram/WhatsApp/Viber (controls),
   via `google-play-scraper`. See [`docs/phase1-data-collection.md`](docs/phase1-data-collection.md).
2. **EDA** — weekly rating & review-volume trends, checked visually before
   any statistics. See [`docs/phase2-eda.md`](docs/phase2-eda.md).
3. **Diff-in-differences** — OLS regression (`rating ~ treatment*post`),
   robust (HC1) standard errors, parallel-trends pre-check. See
   [`docs/phase3-diff-in-diff.md`](docs/phase3-diff-in-diff.md).
4. **Business interpretation** — plain-language conclusion, real review
   quotes, rule-based complaint-theme tagging, explicit limitations. See
   [`docs/phase4-business-interpretation.md`](docs/phase4-business-interpretation.md).
5. **Tableau dashboard** — trend chart, KPI card, complaint-theme
   breakdown. [Add Tableau Public link here once published.]

## Repo structure

```
scripts/
  01_scrape_reviews.py       # Phase 1 - Google Play scraper
  02_eda.py                  # Phase 2 - trend plots
  03_diff_in_diff.py         # Phase 3 - DiD regression + parallel-trends check
  04_prepare_tableau_export.py  # Phase 4b - complaint-theme tagging + Tableau export
data/
  raw/           # one CSV per app, straight from the scraper
  processed/     # cleaned/combined tables used by every later phase
docs/
  phase1-data-collection.md
  phase2-eda.md
  phase3-diff-in-diff.md
  phase4-business-interpretation.md
  phase5-tableau-guide.md
  figures/       # the two EDA plots
```

## Reproducing it

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install google-play-scraper pandas numpy statsmodels matplotlib scipy

python scripts/01_scrape_reviews.py
python scripts/02_eda.py
python scripts/03_diff_in_diff.py
python scripts/04_prepare_tableau_export.py
```

Note: re-running the scraper will pull in newer reviews (this is a live
app), so exact numbers may drift slightly from the ones quoted above,
which reflect the dataset as scraped on 2026-07-17.

## Tech stack

Python (pandas, statsmodels, matplotlib), `google-play-scraper`, Tableau Public.

## Limitations (short version — full version in `docs/phase4-business-interpretation.md`)

Google Play reviewers are a self-selected, anger-skewed sample; a rating
drop is not proof of actual user churn; the review flood mixes in some
unrelated complaints; the parallel-trends assumption is only verified for
the pre-event window itself.
