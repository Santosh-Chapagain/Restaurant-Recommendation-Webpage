import os
from typing import List, Dict

import pandas as pd


_DF_CACHE = None


def _load_df() -> pd.DataFrame:
    global _DF_CACHE
    if _DF_CACHE is not None:
        return _DF_CACHE

    # Prefer processed artifact if available
    base_dir = os.path.dirname(__file__)
    artifact_path = os.path.join(base_dir, "artifacts", "df8.csv")
    data_path = os.path.join(os.path.dirname(base_dir), "data", "zomato.csv")

    if os.path.exists(artifact_path):
        df = pd.read_csv(artifact_path)
    elif os.path.exists(data_path):
        df = pd.read_csv(data_path)
    else:
        raise FileNotFoundError(
            "Neither artifacts/df8.csv nor data/zomato.csv found")

    _DF_CACHE = df
    return df


def _normalize_keywords(text: str) -> List[str]:
    return [t.strip().lower() for t in text.split(",") if t.strip()]


def recommend_restaurants(
        dishes: str,
        location: str,
        budget_min: int,
        budget_max: int,
        top_n: int = 3,
) -> List[Dict]:
    """Simple heuristic recommender using artifact data.

    - Filters by location (exact match on `location` column, case-insensitive)
    - Filters by budget range using `approx_cost(for two people)` column
    - Scores by sum of dish keyword columns present + normalized rating
    """

    df = _load_df().copy()

    # Normalize columns we rely on
    col_name = "name"
    col_rate = "rate"
    col_loc = "location"
    col_cost = "approx_cost(for two people)"

    # Clean inputs
    loc_norm = (location or "").strip().lower()
    dish_tokens = _normalize_keywords(dishes or "")

    # Location filter (case-insensitive exact)
    if loc_norm:
        df = df[df[col_loc].str.lower() == loc_norm]

    # Budget filter
    if budget_min and col_cost in df.columns:
        df = df[df[col_cost].fillna(0) >= budget_min]
    if budget_max and col_cost in df.columns and budget_max > 0:
        df = df[df[col_cost].fillna(0) <= budget_max]

    if df.empty:
        return []

    # Score rows: match dish keyword columns (binary/numeric features present in df8.csv)
    score = pd.Series(0.0, index=df.index)
    for token in dish_tokens:
        if token in df.columns:
            score = score + df[token].fillna(0).astype(float)
        else:
            # Attempt to match common variants (e.g., 'chicken biryani')
            matching_cols = [c for c in df.columns if token in c.lower()]
            if matching_cols:
                score = score + \
                    df[matching_cols].fillna(0).astype(float).sum(axis=1)

    # Add normalized rating component
    if col_rate in df.columns:
        try:
            rate_norm = (df[col_rate].astype(float) - df[col_rate].astype(float).min()) / (
                df[col_rate].astype(float).max() -
                df[col_rate].astype(float).min() + 1e-9
            )
            score = score + 0.5 * rate_norm
        except Exception:
            pass

    df = df.assign(_score=score)
    df_sorted = df.sort_values(["_score", col_rate], ascending=[False, False])

    # Build response rows
    results = []
    for _, row in df_sorted.head(top_n).iterrows():
        tags = []
        # Collect up to 5 strongest matching dish columns
        if dish_tokens:
            matched_cols = []
            for token in dish_tokens:
                matched_cols += [c for c in df.columns if token in c.lower()]
            # Unique and sort by value descending
            matched_cols = list(dict.fromkeys(matched_cols))
            tags = [
                c.replace("cuisine_", "").replace("_", " ").title()
                for c in sorted(matched_cols, key=lambda c: row.get(c, 0), reverse=True)[:5]
            ]

        results.append(
            {
                "name": row.get(col_name, "Unknown"),
                "location": row.get(col_loc, ""),
                "rating": float(row.get(col_rate, 0) or 0),
                "online_order": bool(int(row.get("online_order", 0) or 0)) if "online_order" in df.columns else False,
                "approx_cost": int(float(row.get(col_cost, 0) or 0)) if col_cost in df.columns else None,
                "tags": tags,
            }
        )

    return results
