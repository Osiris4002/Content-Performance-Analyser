
import io
import re
import math
import zipfile
from urllib.parse import urlparse, urljoin

import streamlit as st
import requests
from bs4 import BeautifulSoup
from collections import Counter

from content_analyzer.crawler import fetch_page, extract_main_text, extract_images
from content_analyzer.text_analysis import (
    get_basic_text_stats, keyword_stats, readability_scores, sentiment_score, text_fingerprint
)
from content_analyzer.seo_checks import run_seo_checks
from content_analyzer.image_analysis import analyze_images
from content_analyzer.engagement import load_ga_csv, compute_engagement_score
from content_analyzer.scoring import aggregate_scores
from content_analyzer.suggestions import generate_suggestions


st.set_page_config(page_title="Content Performance Analyzer", layout="wide")

st.title("🧠 Content Performance Analyzer")
st.caption("Smart Blog Evaluation & Optimization Tool — SEO • Readability • Design • Engagement")


with st.expander("ℹ️ What this tool does"):
    st.markdown("""
    - Crawl a blog post URL or paste HTML/text
    - Check **SEO tags**, **keyword density**, **readability**, **images/design**
    - Optionally load **Google Analytics CSV** for engagement metrics
    - Generate a **weighted score** and **actionable suggestions**
    """)

# Sidebar inputs
st.sidebar.header("Input")
mode = st.sidebar.radio("Input mode", ["URL", "Raw HTML/Text"])

url = None
html_raw = None
domain = None

if mode == "URL":
    url = st.sidebar.text_input("Blog Post URL", placeholder="https://example.com/blog/post")
    fetch_btn = st.sidebar.button("Fetch")
else:
    html_raw = st.sidebar.text_area("Paste HTML or Plain Text", height=200)
    fetch_btn = st.sidebar.button("Analyze")

ga_file = st.sidebar.file_uploader("Optional: Google Analytics CSV", type=["csv"])
st.sidebar.markdown("Expected columns (flexible): `pageviews`, `avg_time_on_page`/`avgSessionDuration`, `bounce_rate`")

col_action1, col_action2 = st.columns([1,1])

if fetch_btn:
    if mode == "URL" and not url:
        st.error("Please enter a URL.")
        st.stop()

    # Fetch + parse
    if mode == "URL":
        try:
            resp, final_url = fetch_page(url)
        except Exception as e:
            st.error(f"Failed to fetch URL: {e}")
            st.stop()
        if not resp or not resp.text:
            st.error("No content fetched.")
            st.stop()
        html = resp.text
        domain = urlparse(final_url).netloc
    else:
        html = html_raw or ""
        final_url = None
        domain = None

    soup = BeautifulSoup(html, "html.parser")

    # Main text extraction
    main_text = extract_main_text(html)
    images = extract_images(soup, base_url=final_url)

    # Text stats
    basic_stats = get_basic_text_stats(main_text)
    kw_stats = keyword_stats(main_text)
    readability = readability_scores(main_text)
    sentiment = sentiment_score(main_text)
    fingerprint = text_fingerprint(main_text)
    st.subheader("DEBUG INFO")
    st.write("Text length:", len(main_text))
    st.write("Words:", basic_stats['word_count'])
    # SEO checks
    seo = run_seo_checks(soup, base_url=final_url)

    # Image/design analysis
    img_report = analyze_images(images)

    # GA integration
    ga_metrics = None
    engagement = None
    if ga_file is not None:
        try:
            ga_metrics = load_ga_csv(ga_file)
            engagement = compute_engagement_score(ga_metrics)
        except Exception as e:
            st.warning(f"Could not parse GA CSV: {e}")

    # Scoring
    final_scores = aggregate_scores(
        seo_score=seo['score'],
        readability_score=readability['flesch_reading_ease_score_norm'],
        engagement_score=engagement['score'] if engagement else None,
        design_score=img_report['design_score'],
        originality_score=100.0  # placeholder: 100 unless future duplicate DB is supplied
    )

    # Suggestions
    suggestions = generate_suggestions(
        seo=seo, readability=readability, kw_stats=kw_stats, images=img_report, engagement=engagement
    )

    # ------------------ UI ------------------
    st.subheader("Overall Score")
    st.metric(label="Weighted Score (0–100)", value=f"{final_scores['weighted_total']:.1f}")
    with st.expander("Score Breakdown"):
        st.json(final_scores)

    # 2-column layout
    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Content Overview")
        st.markdown(f"**Text length:** {basic_stats['char_count']} chars, {basic_stats['word_count']} words, {basic_stats['sentence_count']} sentences")
        st.markdown(f"**Unique words:** {basic_stats['unique_words']} | **Lexical diversity:** {basic_stats['lexical_diversity']:.2f}")
        st.text_area("Extracted Main Text", main_text[:5000], height=200)

        st.subheader("Keyword Density (Top 20)")
        if kw_stats['top_terms']:
            st.dataframe(kw_stats['df'].head(20))
        else:
            st.info("Not enough text for keyword analysis.")

        st.subheader("Readability")
        st.json({k: v for k, v in readability.items() if not k.endswith("_norm")})
        st.markdown(f"**Normalized readability score:** {readability['flesch_reading_ease_score_norm']:.1f}/100")

        st.subheader("Sentiment (VADER)")
        st.json(sentiment)

    with right:
        st.subheader("SEO Checks")
        st.json(seo)

        st.subheader("Images / Design")
        if img_report['images']:
            st.dataframe(img_report['df'][['src', 'width', 'height', 'has_alt', 'filesize_kb', 'score']])
        else:
            st.info("No images found.")
        st.markdown(f"**Design/Image Score:** {img_report['design_score']:.1f}/100")

        if engagement:
            st.subheader("Engagement (GA)")
            st.json(engagement)

    st.subheader("🎯 Suggestions")
    for s in suggestions:
        st.markdown(f"- {s}")

    st.subheader("Tech Artifacts")
    st.code(f"Text fingerprint (SHA1): {fingerprint}")

else:
    st.info("Provide a URL or paste HTML/text, then click **Fetch/Analyze** in the sidebar.")
