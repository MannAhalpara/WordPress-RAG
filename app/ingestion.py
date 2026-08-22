import html
from html.parser import HTMLParser
import re
import requests
from langchain_core.documents import Document

from app.config import WORDPRESS_API_URL

DEFAULT_API_URL = WORDPRESS_API_URL


class HTMLFilter(HTMLParser):
    """Simple HTML parser to extract raw text content from HTML tags."""

    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        self.text.append(data)


def clean_html(raw_html: str) -> str:
    """Strips HTML tags, unescapes HTML entities, and normalizes whitespace."""
    if not raw_html:
        return ""
    parser = HTMLFilter()
    parser.feed(raw_html)
    text = "".join(parser.text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fetch_wordpress_documents(
    api_url: str = DEFAULT_API_URL, timeout: int = 10
) -> list[Document]:
    """Fetches posts from WordPress REST API, cleans content, and constructs

    LangChain Document objects with post metadata.
    """
    response = requests.get(api_url, timeout=timeout)
    response.raise_for_status()

    posts = response.json()
    documents = []

    for post in posts:
        post_id = post.get("id")

        # Extract title
        title_obj = post.get("title", {})
        if isinstance(title_obj, dict):
            raw_title = title_obj.get("rendered", "")
        else:
            raw_title = str(title_obj)
        source_title = html.unescape(raw_title).strip()

        # Extract URL
        url = post.get("link", "")

        # Extract & clean content
        content_obj = post.get("content", {})
        if isinstance(content_obj, dict):
            raw_content = content_obj.get("rendered", "")
        else:
            raw_content = str(content_obj)
        clean_content = clean_html(raw_content)

        doc = Document(
            page_content=clean_content,
            metadata={
                "post_id": post_id,
                "source_title": source_title,
                "url": url,
            },
        )
        documents.append(doc)

    return documents
