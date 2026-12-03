import os

from langchain.tools import tool
from dotenv import load_dotenv
from tavily import TavilyClient
from rich  import print
import requests

from bs4 import BeautifulSoup as bs
from readability import Document
import trafilatura
import re

load_dotenv()

tavily = TavilyClient(api_key=os.getenv('TAVILY_API_KEY'))

@tool
def web_search(query:str)->str:
    """Search the web for recent, factual, or real-time information on a topic.

    Use this tool when you need to find current events, verify facts, or discover
    relevant URLs before reading them in full with `scrape_url`. Do not use this
    tool if the user has already provided a direct URL to read.

    Args:
        query: A concise, keyword-focused search query (e.g., "LangChain tool calling tutorial").

    Returns:
        Up to 5 search results, each containing a result index, page title,
        URL, and a brief 300-character content snippet.
    """
    results = tavily.search(query=query,
                            max_results=5)

    out = []

    for i,r in enumerate(results.get('results',[])):
        out.append(
            f"# {i}.\n"
            f"Title: {r.get('title','No title')}\n"
            f"URL: {r.get('url','No URL')}\n"
            f"Snippet: {r.get('content','**[NIL]**')[:300]}\n"
        )

    return f"\n{'-'*25}\n".join(out)

@tool
def scrape_url(url: str) -> str:
    """Fetch and extract the main readable text content from a specific webpage URL.

    Use this tool when you have a direct URL and need to read its full article,
    blog post, documentation, or page content. Do not use this tool to search
    for information—use web_search first to find relevant URLs.

    Args:
        url: The complete HTTP or HTTPS URL of the webpage to scrape
            (e.g., 'https://en.wikipedia.org/wiki/Web_scraping').

    Returns:
        Cleaned plain text extracted from the webpage (up to 5,000 characters),
        or an error message if the page cannot be fetched or read.
    """

    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/124.0 Safari/537.36'
        ),
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.google.com',
    }

    try:
        # Fetch Page
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        html = response.text

        # Strategy 1 -> trafilatura (BEST for blogs/articles)
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )

        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', extracted).strip()
            return cleaned[:5000]

        # Strategy 2 -> Readability
        doc = Document(html)
        clean_html = doc.summary()

        soup = bs(clean_html, 'html.parser')

        for tag in soup([
            'script',
            'style',
            'nav',
            'footer',
            'header',
            'aside',
            'form'
        ]):
            tag.decompose()

        text = soup.get_text(separator=' ', strip=True)

        if text and len(text.strip()) > 200:
            cleaned = re.sub(r'\s+', ' ', text).strip()
            return cleaned[:5000]

        # Strategy 3: fallback full page extraction
        soup = bs(html, 'html.parser')

        for tag in soup([
            'script',
            'style',
            'nav',
            'footer',
            'header',
            'aside',
            'form'
        ]):
            tag.decompose()

        text = soup.get_text(separator=' ', strip=True)
        cleaned = re.sub(r'\s+', ' ', text).strip()
        return cleaned[:5000] if cleaned else 'No readable content found'

    except requests.RequestException as e:
        return f'Request error: {e}'
    except Exception as e:
        return f'Scraping Error: {e}'