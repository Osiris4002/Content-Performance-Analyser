
from typing import Tuple, List, Dict, Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

def fetch_page(url: str, timeout: int = 20) -> Tuple[requests.Response, str]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Content Performance Analyzer; +https://example.com)"
    }
    resp = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
    resp.raise_for_status()
    return resp, resp.url

def extract_main_text(html: str) -> str:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    # Try multiple strategies
    selectors = [
        "article",
        "main",
        "[class*=content]",
        "[class*=article]",
        "[class*=post]",
        "[id*=content]",
        "[id*=article]"
    ]

    best_text = ""

    for sel in selectors:
        elements = soup.select(sel)
        for el in elements:
            text = el.get_text(" ", strip=True)
            if len(text) > len(best_text):
                best_text = text

    # fallback
    if len(best_text) < 200:
        best_text = soup.get_text(" ", strip=True)

    return " ".join(best_text.split())

def extract_images(soup: BeautifulSoup, base_url: Optional[str] = None) -> List[Dict]:
    imgs = []
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue
        if base_url:
            src = urljoin(base_url, src)
        w = _safe_int(img.get("width"))
        h = _safe_int(img.get("height"))
        alt = img.get("alt")
        imgs.append({
            "src": src, "width": w, "height": h, "alt": alt
        })
    return imgs

def _safe_int(x):
    try:
        return int(x)
    except Exception:
        return None
