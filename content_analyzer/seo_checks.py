
from typing import Dict, Optional
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

def run_seo_checks(soup: BeautifulSoup, base_url: Optional[str]) -> Dict:
    out = {}

    # Title & meta
    title_tag = soup.title.string.strip() if soup.title and soup.title.string else ""
    meta_desc = ""
    md = soup.find("meta", attrs={"name":"description"})
    if md and md.get("content"):
        meta_desc = md["content"].strip()

    h1 = soup.find("h1")
    h1_text = h1.get_text(" ", strip=True) if h1 else ""

    # Canonical
    canonical = ""
    link_canon = soup.find("link", rel=lambda x: x and "canonical" in x.lower())
    if link_canon and link_canon.get("href"):
        canonical = link_canon["href"].strip()

    # Robots meta
    robots = ""
    meta_robots = soup.find("meta", attrs={"name":"robots"})
    if meta_robots and meta_robots.get("content"):
        robots = meta_robots["content"].strip()

    # Images alt coverage
    imgs = soup.find_all("img")
    imgs_with_alt = [im for im in imgs if im.get("alt")]
    alt_ratio = (len(imgs_with_alt) / len(imgs))*100 if imgs else 100.0

    # Internal links count
    internal_links = 0
    external_links = 0
    domain = urlparse(base_url).netloc if base_url else None
    for a in soup.find_all("a"):
        href = a.get("href")
        if not href: 
            continue
        href_abs = urljoin(base_url, href) if base_url else href
        if domain and urlparse(href_abs).netloc == domain:
            internal_links += 1
        else:
            external_links += 1

    # Basic heuristics for scoring (0-100)
    score = 0
    # Title length 30-65 ideal
    if 30 <= len(title_tag) <= 65:
        score += 20
    elif 10 <= len(title_tag) <= 75:
        score += 10

    # Meta description 70-160 ideal
    if 70 <= len(meta_desc) <= 160:
        score += 20
    elif 30 <= len(meta_desc) <= 180:
        score += 10

    # H1 presence
    if h1_text:
        score += 15

    # Canonical present
    if canonical:
        score += 10

    # Robots not blocking indexing
    if "noindex" not in robots.lower():
        score += 10
    else:
        score -= 10

    # Alt text coverage
    if alt_ratio >= 80:
        score += 15
    elif alt_ratio >= 50:
        score += 8

    # Internal links
    if internal_links >= 5:
        score += 10
    elif internal_links >= 2:
        score += 5

    score = max(0, min(100, score))

    return {
        "title": title_tag,
        "meta_description": meta_desc,
        "h1": h1_text,
        "canonical": canonical,
        "robots": robots,
        "image_alt_coverage_%": round(alt_ratio, 2),
        "internal_links": internal_links,
        "external_links": external_links,
        "score": score
    }
