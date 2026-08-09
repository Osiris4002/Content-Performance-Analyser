# Content Performance Analyser

A tool that evaluates online content across SEO, readability, design, and engagement in one
integrated system — instead of the single-purpose tools (Grammarly, Yoast) most creators piece
together.

## Problem
No existing tool combines SEO, readability, design quality, and engagement analysis into one
place, making it hard for creators to get a holistic view of content performance.

## Solution
Six independent, modular components:
- **Crawler** — pulls article text and images from a URL
- **Text Analysis** — keyword density, Flesch Reading Ease / Flesch-Kincaid readability
- **SEO Checks** — meta tags, titles, H1s, canonical links, internal/external links
- **Image Analysis** — alt text presence, file size, dimensions
- **Engagement** — optional Google Analytics CSV import for pageviews/bounce rate
- **Scoring & Suggestions** — weighted score (SEO 30%, Readability 20%, Engagement 25%,
  Design 15%, Originality 10%) with actionable recommendations

## Tech Stack
Python 3.11 · Streamlit · BeautifulSoup4 · Pandas · NumPy · Matplotlib

## My Contribution
Designed and built the full modular architecture and scoring system as a self-driven project.

## Getting Started
```bash
pip install -r requirements.txt
streamlit run app.py
```
Then open `http://localhost:8501`.

## License
MIT
