
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity


STOP_WORDS = {
    "the", "is", "are", "was", "were", "and", "or",
    "a", "an", "to", "of", "in", "on", "for", "with",
    "this", "that", "it", "as", "by", "be", "at",
    "from", "your", "you", "we", "our", "their"
}


def clean_text(text):
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())

    return [
        word for word in words
        if word not in STOP_WORDS
    ]


def analyze_keywords(text):
    words = clean_text(text)

    if not words:
        return {
            "keywords": [],
            "clusters": {},
            "message": "Not enough text for keyword analysis."
        }

    counts = Counter(words)

    total = len(words)

    keywords = [
        {
            "keyword": word,
            "frequency": frequency,
            "density": round(frequency / total * 100, 2)
        }
        for word, frequency in counts.most_common(20)
    ]

    return {
        "keywords": keywords,
        "clusters": {},
        "message": "Keyword frequency analysis completed."
    }


def cluster_keywords(text):
    documents = [
        sentence.strip()
        for sentence in re.split(r"[.!?]", text)
        if len(sentence.split()) >= 3
    ]

    if len(documents) < 3:
        return {}

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=100
    )

    try:
        matrix = vectorizer.fit_transform(documents)

        if matrix.shape[1] == 0:
            return {}

        n_clusters = min(3, len(documents))

        model = KMeans(
            n_clusters=n_clusters,
            random_state=42,
            n_init=10
        )

        labels = model.fit_predict(matrix)

        results = {}

        for index, label in enumerate(labels):
            results.setdefault(
                f"Cluster {label + 1}", []
            ).append(documents[index])

        return results

    except ValueError:
        return {}

import re
from bs4 import BeautifulSoup


def search_keyword(pages, target_keyword):
    """
    Search a manually entered keyword across crawled pages.
    Returns page-wise keyword frequency and placement.
    """

    keyword = target_keyword.strip()

    if not keyword:
        return []

    results = []

    for page in pages:

        soup = BeautifulSoup(page["html"], "html.parser")

        # Extract page title
        title_tag = soup.find("title")
        title = title_tag.get_text(" ", strip=True) if title_tag else ""

        # Extract meta description
        meta_tag = soup.find(
            "meta",
            attrs={"name": lambda value: value and value.lower() == "description"}
        )

        description = (
            meta_tag.get("content", "").strip()
            if meta_tag else ""
        )

        # Extract H1 and H2 headings
        h1_text = " ".join(
            tag.get_text(" ", strip=True)
            for tag in soup.find_all("h1")
        )

        h2_text = " ".join(
            tag.get_text(" ", strip=True)
            for tag in soup.find_all("h2")
        )

        # Remove non-content elements
        for tag in soup([
            "script", "style", "noscript",
            "svg", "head"
        ]):
            tag.decompose()

        # Extract body text
        body_text = soup.get_text(" ", strip=True)

        # Count exact phrase occurrences, case-insensitive
        pattern = re.compile(
            r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
            re.IGNORECASE
        )

        def count_matches(text):
            return len(pattern.findall(text))

        title_count = count_matches(title)
        description_count = count_matches(description)
        h1_count = count_matches(h1_text)
        h2_count = count_matches(h2_text)
        body_count = count_matches(body_text)

        total_frequency = (
            title_count
            + description_count
            + h1_count
            + h2_count
            + body_count
        )

        # Calculate density using body content
        total_words = len(body_text.split())

        density = (
            round(body_count / total_words * 100, 2)
            if total_words else 0
        )

        if total_frequency > 0:

            results.append({
                "URL": page["url"],
                "Keyword": keyword,
                "Total Frequency": total_frequency,
                "Body Frequency": body_count,
                "Keyword Density (%)": density,
                "In Title": "Yes" if title_count else "No",
                "In Description": "Yes" if description_count else "No",
                "In H1": "Yes" if h1_count else "No",
                "In H2": "Yes" if h2_count else "No"
            })

    return results
