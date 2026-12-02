
# SEO Automation Tool

## Project Overview
A Python-based website SEO automation application
that crawls website pages, checks SEO elements,
extracts keywords and provides recommendations.

## Features
- Website crawling
- On-page SEO analysis
- Technical SEO checks
- Keyword frequency analysis
- TF-IDF keyword clustering using KMeans
- SEO score calculation
- SEO recommendations
- CSV report export

## Technologies
- Python
- Streamlit
- BeautifulSoup
- Requests
- Pandas
- Scikit-learn
- Plotly

## Installation

```bash
pip install -r requirements.txt
```

## Run Application

```bash
python -m streamlit run app.py
```

## How It Works
1. Enter a website URL.
2. Crawl website pages.
3. Extract website HTML.
4. Analyze SEO elements.
5. Extract keywords.
6. Perform keyword clustering.
7. Display SEO scores and recommendations.
8. Download the report.

## Limitations
- Search volume is not retrieved.
- Keyword ranking positions are not measured.
- JavaScript-rendered content may not be extracted.
- The SEO score is an internal checklist score,
  not an official Google ranking metric.

## Future Scope
- Google Search Console integration
- External keyword research API
- AI-powered SEO recommendations
- PDF report generation
- More advanced technical SEO checks
