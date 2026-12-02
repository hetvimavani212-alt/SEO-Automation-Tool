
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag
from collections import deque
import ipaddress
import socket
import time


HEADERS = {
    "User-Agent": "SEODemoBot/1.0 (Educational SEO audit)"
}


def is_safe_url(url):
    """Basic protection against private and local network targets."""
    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        host = parsed.hostname

        if not host:
            return False

        if host.lower() == "localhost":
            return False

        addresses = socket.getaddrinfo(host, None)

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (ValueError, socket.gaierror, OSError):
        return False


def normalize_url(url):
    url = urldefrag(url.strip())[0]
    parsed = urlparse(url)

    return parsed._replace(fragment="").geturl()


def get_page(url):
    if not is_safe_url(url):
        return None, None, "Unsafe or invalid URL"

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15,
            allow_redirects=True
        )

        if not is_safe_url(response.url):
            return None, None, "Unsafe redirect destination"

        if "text/html" not in response.headers.get(
            "Content-Type", ""
        ).lower():
            return None, None, "Not an HTML page"

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        return response, soup, None

    except requests.RequestException as error:
        return None, None, str(error)


def extract_links(soup, base_url):
    links = set()
    domain = urlparse(base_url).netloc

    for tag in soup.find_all("a", href=True):
        link = urljoin(base_url, tag["href"])
        link = normalize_url(link)

        parsed = urlparse(link)

        if (
            parsed.scheme in ("http", "https")
            and parsed.netloc == domain
        ):
            links.add(link)

    return links


def crawl_website(start_url, max_pages=5, delay=1):
    start_url = normalize_url(start_url)

    if not is_safe_url(start_url):
        return [], ["Invalid or unsafe starting URL"]

    domain = urlparse(start_url).netloc

    response, soup, error = get_page(start_url)

    if error:
        return [], [error]

    # Check robots.txt before crawling additional pages.
    from urllib.robotparser import RobotFileParser

    robots_url = urljoin(start_url, "/robots.txt")
    robots = RobotFileParser()
    robots.set_url(robots_url)

    try:
        robots.read()
    except Exception:
        return [], ["Unable to verify robots.txt; crawling stopped."]

    pages = []
    errors = []
    queue = deque([start_url])
    visited = set()

    while queue and len(pages) < max_pages:
        current_url = queue.popleft()

        if current_url in visited:
            continue

        visited.add(current_url)

        if not robots.can_fetch(HEADERS["User-Agent"], current_url):
            errors.append(f"Blocked by robots.txt: {current_url}")
            continue

        if current_url == start_url:
            current_response, current_soup = response, soup
        else:
            time.sleep(max(delay, 1))
            current_response, current_soup, error = get_page(
                current_url
            )

            if error:
                errors.append(f"{current_url}: {error}")
                continue

        pages.append({
            "url": current_url,
            "status_code": current_response.status_code,
            "title": (
                current_soup.title.get_text(strip=True)
                if current_soup.title else ""
            ),
            "html": str(current_soup)
        })

        for link in extract_links(current_soup, current_url):
            if (
                urlparse(link).netloc == domain
                and link not in visited
            ):
                queue.append(link)

    return pages, errors
