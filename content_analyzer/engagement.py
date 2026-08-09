
import io
import pandas as pd

def load_ga_csv(file_like) -> pd.DataFrame:
    df = pd.read_csv(file_like)
    # Normalize likely column names
    rename_map = {}
    for col in df.columns:
        lc = col.lower()
        if "pageview" in lc:
            rename_map[col] = "pageviews"
        if "avg_time" in lc or "avg session" in lc or "avg_session" in lc or "avg. session" in lc:
            rename_map[col] = "avg_time_on_page"
        if "bounce" in lc:
            rename_map[col] = "bounce_rate"
    df = df.rename(columns=rename_map)
    return df

def compute_engagement_score(df: pd.DataFrame) -> dict:
    # Expect columns: pageviews, avg_time_on_page (in seconds), bounce_rate (%)
    # Fill defaults
    pv = df["pageviews"].fillna(0) if "pageviews" in df.columns else pd.Series([0])
    t = df["avg_time_on_page"].fillna(0) if "avg_time_on_page" in df.columns else pd.Series([0])
    b = df["bounce_rate"].fillna(0) if "bounce_rate" in df.columns else pd.Series([50])

    # Aggregate
    pageviews = pv.sum()
    avg_time = t.mean()
    bounce = b.mean()

    # Heuristic score: higher pv/time, lower bounce
    # Normalize with soft caps
    pv_score = min(100.0, (pageviews / 10000.0) * 100.0)   # 10k pv => 100
    time_score = min(100.0, (avg_time / 180.0) * 100.0)    # 3 minutes => 100
    bounce_score = max(0.0, 100.0 - bounce)                # 0% bounce => 100

    score = (0.45 * pv_score) + (0.35 * time_score) + (0.20 * bounce_score)

    return {
        "pageviews_total": float(pageviews),
        "avg_time_on_page_sec": float(avg_time),
        "bounce_rate_%": float(bounce),
        "score": float(score)
    }
