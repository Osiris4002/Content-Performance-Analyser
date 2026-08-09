
from typing import Optional, Dict

def aggregate_scores(
    seo_score: float,
    readability_score: float,
    engagement_score: Optional[float],
    design_score: float,
    originality_score: float = 100.0,
    weights: Dict[str, float] = None
) -> Dict[str, float]:

    # Default weights based on PPT
    if weights is None:
        weights = {
            "seo": 0.30,
            "readability": 0.20,
            "engagement": 0.25,
            "design": 0.15,
            "originality": 0.10
        }

    # If no GA provided, re-distribute engagement weight to others proportionally
    if engagement_score is None:
        no_engagement_weight = weights["engagement"]
        # re-distribute to seo/readability/design/originality proportionally to their weights
        total_other = weights["seo"] + weights["readability"] + weights["design"] + weights["originality"]
        for k in ["seo","readability","design","originality"]:
            weights[k] += no_engagement_weight * (weights[k]/total_other)
        weights["engagement"] = 0.0
        engagement_score = 0.0

    weighted_total = (
        weights["seo"] * seo_score +
        weights["readability"] * readability_score +
        weights["engagement"] * engagement_score +
        weights["design"] * design_score +
        weights["originality"] * originality_score
    ) # convert (0-1) weights with (0-100) subscores to 0-100

    return {
        "seo": seo_score,
        "readability": readability_score,
        "engagement": engagement_score,
        "design": design_score,
        "originality": originality_score,
        "weighted_total": weighted_total,
        "weights_used": weights
    }
