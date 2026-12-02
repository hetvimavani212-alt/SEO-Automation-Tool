
import streamlit as st
import pandas as pd
import plotly.express as px

from crawl import crawl_website
from seo import analyze_seo
from keyword_analyzer import analyze_keywords, cluster_keywords
from keyword_analyzer import search_keyword

st.set_page_config(
    page_title="SEO Automation Tool",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 SEO Automation Dashboard")

st.write(
    "Analyze website SEO, discover keywords "
    "and identify optimization opportunities."
)

st.sidebar.header("Crawler Settings")

max_pages = st.sidebar.slider(
    "Maximum pages",
    min_value=1,
    max_value=20,
    value=5
)

url = st.text_input(
    "Enter Website URL",
    placeholder="https://example.com"
)

if st.button("Analyze Website", type="primary"):

    if not url.strip():
        st.warning("Please enter a website URL.")

    else:

        with st.spinner("Crawling and analyzing website..."):

            pages, errors = crawl_website(
                url.strip(),
                max_pages=max_pages
            )

            if not pages:
                st.error("Could not analyze the website.")

            else:

                results = [
                    analyze_seo(page)
                    for page in pages
                ]

                st.success(
                    f"Successfully analyzed {len(results)} pages."
                )

                scores = [
                    result["score"]
                    for result in results
                ]

                average_score = round(
                    sum(scores) / len(scores)
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Overall SEO Score",
                    f"{average_score}/100"
                )

                col2.metric(
                    "Pages Analyzed",
                    len(results)
                )

                col3.metric(
                    "Average Word Count",
                    round(
                        sum(r["word_count"] for r in results)
                        / len(results)
                    )
                )

                st.subheader("SEO Score Overview")

                chart = px.bar(
                    x=[r["url"] for r in results],
                    y=scores,
                    labels={
                        "x": "Website Pages",
                        "y": "SEO Score"
                    },
                    range_y=[0, 100]
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True
                )

                st.subheader("Page-wise SEO Results")

                df = pd.DataFrame([
                    {
                        "URL": r["url"],
                        "Title": r["title"],
                        "SEO Score": r["score"],
                        "Word Count": r["word_count"],
                        "Missing Alt": r["missing_alt"]
                    }
                    for r in results
                ])

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                selected = st.selectbox(
                    "Select page for detailed analysis",
                    options=range(len(results)),
                    format_func=lambda i: results[i]["url"]
                )

                current = results[selected]

                st.subheader("Detailed SEO Analysis")

                st.write("**Title:**", current["title"])
                st.write("**Description:**", current["description"])
                st.write("**H1:**", current["h1"])
                st.write("**H2:**", current["h2"])
                st.write("**Canonical:**", current["canonical"])
                st.write("**HTTPS:**", current["https"])
                st.write("**Robots:**", current["robots"])

                st.subheader("SEO Checklist")

                for check, passed in current["checks"].items():
                    st.write(
                        ("✅ " if passed else "❌ ") + check
                    )

                st.subheader("SEO Recommendations")

                for recommendation in current["recommendations"]:
                    st.info(recommendation)

                st.subheader("Keyword Analysis")

                selected_page = pages[selected]

                from bs4 import BeautifulSoup

                soup = BeautifulSoup(
                    selected_page["html"],
                    "html.parser"
                )

                for tag in soup(["script", "style", "noscript"]):
                    tag.decompose()

                text = soup.get_text(" ", strip=True)

                keyword_data = analyze_keywords(text)

                if keyword_data["keywords"]:

                    keyword_df = pd.DataFrame(
                        keyword_data["keywords"]
                    )

                    st.dataframe(
                        keyword_df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.bar_chart(
                        keyword_df.set_index("keyword")["frequency"]
                    )

                    st.subheader("Keyword Clustering")

                    clusters = cluster_keywords(text)

                    if clusters:
                        for name, sentences in clusters.items():
                            with st.expander(name):
                                for sentence in sentences:
                                    st.write("- ", sentence)
                    else:
                        st.info(
                            "Not enough content to create keyword clusters."
                        )

                st.download_button(
                    "Download SEO Report (CSV)",
                    df.to_csv(index=False),
                    file_name="seo_audit_report.csv",
                    mime="text/csv"
                )

                if errors:
                    with st.expander("Crawling warnings"):
                        for error in errors:
                            st.write(error)

# =====================================
# MANUAL KEYWORD SEARCH
# =====================================

st.divider()

st.header("🔎 Manual Keyword Search")

st.write(
    "Enter a target keyword to check its presence "
    "across all crawled website pages."
)

if "crawled_pages" in st.session_state:

    target_keyword = st.text_input(
        "Enter Target Keyword",
        placeholder="Example: digital marketing",
        key="manual_keyword"
    )

    if st.button("Search Keyword"):

        if not target_keyword.strip():

            st.warning("Please enter a keyword.")

        else:

            with st.spinner("Searching keyword across website pages..."):

                keyword_results = search_keyword(
                    st.session_state["crawled_pages"],
                    target_keyword
                )

            if keyword_results:

                keyword_df = pd.DataFrame(keyword_results)

                total_occurrences = keyword_df[
                    "Total Frequency"
                ].sum()

                matching_pages = len(keyword_df)

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Keyword Occurrences",
                    int(total_occurrences)
                )

                col2.metric(
                    "Pages Containing Keyword",
                    matching_pages
                )

                st.subheader("Keyword Search Results")

                st.dataframe(
                    keyword_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Keyword Report (CSV)",
                    keyword_df.to_csv(index=False),
                    file_name="keyword_search_report.csv",
                    mime="text/csv"
                )

            else:

                st.warning(
                    f"Keyword '{target_keyword}' was not found "
                    "in the crawled website pages."
                )


# =====================================
# MANUAL KEYWORD SEARCH
# =====================================

st.divider()

st.header("🔎 Manual Keyword Search")

st.write(
    "Enter a target keyword to check its presence "
    "across all crawled website pages."
)

if "crawled_pages" in st.session_state:

    target_keyword = st.text_input(
        "Enter Target Keyword",
        placeholder="Example: digital marketing",
        key="manual_keyword"
    )

    if st.button("Search Keyword"):

        if not target_keyword.strip():

            st.warning("Please enter a keyword.")

        else:

            with st.spinner("Searching keyword across website pages..."):

                keyword_results = search_keyword(
                    st.session_state["crawled_pages"],
                    target_keyword
                )

            if keyword_results:

                keyword_df = pd.DataFrame(keyword_results)

                total_occurrences = keyword_df[
                    "Total Frequency"
                ].sum()

                matching_pages = len(keyword_df)

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Keyword Occurrences",
                    int(total_occurrences)
                )

                col2.metric(
                    "Pages Containing Keyword",
                    matching_pages
                )

                st.subheader("Keyword Search Results")

                st.dataframe(
                    keyword_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Keyword Report (CSV)",
                    keyword_df.to_csv(index=False),
                    file_name="keyword_search_report.csv",
                    mime="text/csv"
                )

            else:

                st.warning(
                    f"Keyword '{target_keyword}' was not found "
                    "in the crawled website pages."
                )

else:

    st.info(
        "Please analyze a website first to enable keyword search."
    )

