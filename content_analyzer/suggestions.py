
from typing import List, Dict

def generate_suggestions(seo: Dict, readability: Dict, kw_stats: Dict, images: Dict, engagement: Dict=None) -> List[str]:
    tips = []

    # SEO
    if len(seo.get("title","")) < 30 or len(seo.get("title","")) > 65:
        tips.append("Optimize the title tag to 30–65 characters with a primary keyword near the start.")
    if len(seo.get("meta_description","")) < 70 or len(seo.get("meta_description","")) > 160:
        tips.append("Write a meta description around 70–160 characters that summarizes the value proposition and includes a CTA.")
    if not seo.get("h1"):
        tips.append("Add a clear, descriptive H1 that matches search intent.")
    if not seo.get("canonical"):
        tips.append("Add a canonical URL to prevent duplicate content issues.")
    if "noindex" in (seo.get("robots","").lower()):
        tips.append("Remove `noindex` from robots meta if the page should appear in search.")
    if seo.get("internal_links", 0) < 5:
        tips.append("Add at least 5 contextual internal links to relevant pages for better crawlability.")
    if seo.get("image_alt_coverage_%", 100) < 80:
        tips.append("Add descriptive alt text to images to improve accessibility and image SEO.")

    # Readability
    if readability.get("flesch_reading_ease", 0) < 50:
        tips.append("Simplify language, shorten sentences, and use bullet points to improve readability.")
    if readability.get("avg_words_per_sentence", 0) > 20:
        tips.append("Break long sentences into shorter ones (aim for 12–18 words per sentence).")

    # Keywords
    top_terms = kw_stats.get("top_terms", [])
    if top_terms:
        main_kw = top_terms[0][0]
        tips.append(f"Ensure the primary keyword **{main_kw}** appears in the H1, title, first 100 words, and at least one subheading (H2/H3).")
    else:
        tips.append("Add more topical depth and relevant keywords (use related entities and synonyms).")

    # Images/design
    if images.get("design_score", 0) < 70:
        tips.append("Upgrade images: prefer ≥ 1200px width hero image, consistent aspect ratios, and compress to balance quality/size.")
    if images.get("df") is not None:
        low_alt = images["df"][~images["df"]["has_alt"]]
        if not low_alt.empty:
            tips.append(f"Add alt text for {len(low_alt)} image(s) lacking it.")

    # Engagement
    if engagement:
        if engagement.get("avg_time_on_page_sec", 0) < 60:
            tips.append("Increase on-page engagement: add a compelling intro, TOC, and scannable subheadings early.")
        if engagement.get("bounce_rate_%", 50) > 70:
            tips.append("Reduce bounce: strengthen above-the-fold value and add internal links to retain visitors.")
        if engagement.get("pageviews_total", 0) < 1000:
            tips.append("Promote via email/social and build backlinks to grow traffic.")

    # General
    tips.append("Add a clear CTA (newsletter signup, related guide, or product) near the end.")
    tips.append("Implement structured data (Article/BlogPosting) for rich results.")

    # Deduplicate while preserving order
    seen = set()
    deduped = []
    for t in tips:
        if t not in seen:
            seen.add(t)
            deduped.append(t)
    return deduped
