
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import requests


def analyze_seo(page):
    url = page["url"]
    soup = BeautifulSoup(page["html"], "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    meta = soup.find(
        "meta",
        attrs={"name": lambda x: x and x.lower() == "description"}
    )

    description = (
        meta.get("content", "").strip()
        if meta else ""
    )

    h1 = [
        tag.get_text(" ", strip=True)
        for tag in soup.find_all("h1")
    ]

    h2 = [
        tag.get_text(" ", strip=True)
        for tag in soup.find_all("h2")
    ]

    images = soup.find_all("img")

    missing_alt = [
        img.get("src", "Unknown")
        for img in images
        if not img.get("alt", "").strip()
    ]

    canonical = soup.find(
        "link",
        rel=lambda x: x and "canonical" in x
    )

    viewport = soup.find(
        "meta",
        attrs={"name": "viewport"}
    )

    robots = soup.find(
        "meta",
        attrs={"name": "robots"}
    )

    og_title = soup.find(
        "meta",
        property="og:title"
    )

    text = soup.get_text(" ", strip=True)

    checks = {
        "Page title": bool(title),
        "Title length": 30 <= len(title) <= 60,
        "Meta description": bool(description),
        "Description length": 70 <= len(description) <= 160,
        "H1 heading": bool(h1),
        "Single H1": len(h1) == 1,
        "Image alt text": len(missing_alt) == 0,
        "Canonical tag": bool(canonical),
        "Viewport tag": bool(viewport),
        "Open Graph title": bool(og_title)
    }

    score = round(
        sum(checks.values()) / len(checks) * 100
    )

    recommendations = []

    if not title:
        recommendations.append("Add a descriptive page title.")
    elif not checks["Title length"]:
        recommendations.append("Review page title length.")

    if not description:
        recommendations.append("Add a meta description.")
    elif not checks["Description length"]:
        recommendations.append("Review meta description length.")

    if not h1:
        recommendations.append("Add a main H1 heading.")

    if len(h1) > 1:
        recommendations.append("Review multiple H1 headings.")

    if missing_alt:
        recommendations.append(
            f"Add alt text to {len(missing_alt)} images."
        )

    if not canonical:
        recommendations.append("Add a canonical URL.")

    if not viewport:
        recommendations.append("Add a mobile viewport meta tag.")

    if not og_title:
        recommendations.append("Add an Open Graph title.")

    if not recommendations:
        recommendations.append(
            "Basic SEO checks passed. Review content quality."
        )

    return {
        "url": url,
        "title": title or "Missing",
        "description": description or "Missing",
        "h1": h1,
        "h2": h2,
        "word_count": len(text.split()),
        "total_images": len(images),
        "missing_alt": len(missing_alt),
        "canonical": canonical.get("href") if canonical else "Missing",
        "viewport": bool(viewport),
        "robots": robots.get("content") if robots else "Not specified",
        "https": urlparse(url).scheme == "https",
        "checks": checks,
        "score": score,
        "recommendations": recommendations
    }


def check_link(url):
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "SEODemoBot/1.0"},
            timeout=10,
            allow_redirects=True
        )
        return response.status_code
    except requests.RequestException:
        return "Error"
