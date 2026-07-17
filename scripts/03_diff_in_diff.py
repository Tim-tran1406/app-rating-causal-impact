"""
Phase 3 - Difference-in-Differences.

Question: did Zalo's rating drop MORE than we'd expect from general noise/
seasonality, using Telegram as the counterfactual ("what would have
happened to Zalo without the new ToS")?

Model (OLS on individual reviews, not weekly averages - keeps the real
sample size instead of ~17 weekly points):

    rating = b0 + b1*is_treatment + b2*is_post + b3*(is_treatment*is_post) + e

  - is_treatment = 1 for Zalo reviews, 0 for the control app's reviews
  - is_post      = 1 for reviews on/after 2025-12-26, 0 before
  - b3 (the interaction) IS the diff-in-differences estimate: how much
    MORE Zalo's rating changed, compared to the control's own before/after
    change. That's the number that isolates the ToS effect from anything
    that would have moved both apps anyway (season, general app-store mood).

We use HC1 robust standard errors because the four groups have wildly
different sample sizes (Zalo post-event alone is ~53k reviews vs a few
hundred for the controls) - plain OLS standard errors would be unreliable
here.
"""

from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "reviews.csv"
RESULTS_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "did_results.csv"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["review_date"])
    df["is_post"] = df["is_post_event"].astype(int)
    return df


def run_did(df: pd.DataFrame, control_app: str) -> dict:
    """Diff-in-diff of Zalo vs a single control app."""
    sub = df[df["app"].isin(["zalo", control_app])].copy()
    sub["is_treatment"] = (sub["app"] == "zalo").astype(int)

    model = smf.ols("rating ~ is_treatment * is_post", data=sub).fit(cov_type="HC1")

    interaction = "is_treatment:is_post"
    return {
        "control_app": control_app,
        "n_obs": int(model.nobs),
        "did_estimate": model.params[interaction],
        "ci_low": model.conf_int().loc[interaction, 0],
        "ci_high": model.conf_int().loc[interaction, 1],
        "p_value": model.pvalues[interaction],
        "model": model,
    }


def parallel_trends_check(df: pd.DataFrame, control_app: str) -> None:
    """Pre-event only: does Zalo move with the control before the event?

    This is a sanity check for the DiD assumption, not the causal estimate
    itself. We regress rating on a weekly time trend * treatment, using
    ONLY pre-event data - if the interaction is small/insignificant, Zalo
    and the control were moving together before the event, which is what
    justifies using the control as Zalo's counterfactual.
    """
    pre = df[(df["app"].isin(["zalo", control_app])) & (df["is_post"] == 0)].copy()
    pre["is_treatment"] = (pre["app"] == "zalo").astype(int)
    pre["week"] = (pre["review_date"] - pre["review_date"].min()).dt.days // 7

    model = smf.ols("rating ~ is_treatment * week", data=pre).fit(cov_type="HC1")
    coef = model.params["is_treatment:week"]
    p = model.pvalues["is_treatment:week"]
    print(
        f"  Parallel-trends check (pre-event only, zalo vs {control_app}): "
        f"trend-difference coef = {coef:.4f} (p={p:.3f}) "
        f"{'-> OK, no strong pre-trend divergence' if p > 0.05 else '-> WARNING: pre-trends already diverging'}"
    )


def main() -> None:
    df = load_data()

    print("=== Parallel-trends checks (before trusting the DiD estimate) ===")
    for control in ["telegram", "whatsapp", "viber"]:
        parallel_trends_check(df, control)

    print("\n=== Diff-in-Differences estimates (effect of Zalo's Dec 2025 ToS update on rating) ===")
    rows = []
    for control in ["telegram", "whatsapp", "viber"]:
        result = run_did(df, control)
        rows.append(result)
        print(
            f"\nControl = {control}  (n={result['n_obs']})\n"
            f"  DiD estimate: {result['did_estimate']:.3f} stars "
            f"[95% CI: {result['ci_low']:.3f}, {result['ci_high']:.3f}], "
            f"p = {result['p_value']:.2e}"
        )

    out = pd.DataFrame([
        {k: v for k, v in r.items() if k != "model"} for r in rows
    ])
    out.to_csv(RESULTS_PATH, index=False)
    print(f"\nSaved -> {RESULTS_PATH}")


if __name__ == "__main__":
    main()
