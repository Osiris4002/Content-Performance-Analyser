
import math
from typing import Dict, List
import requests

def analyze_images(images: List[Dict]) -> Dict:
    """
    Heuristic design score:
    - bigger images score higher
    - presence of alt text helps
    - filesize check (HEAD) for basic quality proxy
    """
    img_rows = []
    total_score = 0.0
    if not images:
        return {"images": [], "df": None, "design_score": 50.0}

    import pandas as pd

    for img in images:
        w = img.get("width") or 0
        h = img.get("height") or 0
        has_alt = bool(img.get("alt"))
        src = img["src"]

        # Attempt to fetch filesize via HEAD
        filesize_kb = None
        try:
            r = requests.head(src, timeout=10, allow_redirects=True)
            cl = r.headers.get("Content-Length")
            if cl:
                filesize_kb = round(int(cl)/1024, 1)
        except Exception:
            pass

        # Score heuristics
        size_score = 0
        if w*h >= 800*600:
            size_score = 40
        elif w*h >= 400*300:
            size_score = 25
        elif w*h > 0:
            size_score = 10

        alt_score = 15 if has_alt else 0

        file_score = 0
        if filesize_kb is not None:
            if filesize_kb >= 150:
                file_score = 20
            elif filesize_kb >= 50:
                file_score = 10

        score = size_score + alt_score + file_score
        score = max(0, min(100, score))

        img_rows.append({
            "src": src, "width": w, "height": h, "has_alt": has_alt,
            "filesize_kb": filesize_kb, "score": score
        })
        total_score += score

    df = pd.DataFrame(img_rows)
    design_score = float(df["score"].mean()) if not df.empty else 50.0
    return {"images": img_rows, "df": df, "design_score": design_score}
