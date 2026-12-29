
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print

# --------------------------------------------------
# ENVIRONMENT SETUP
# --------------------------------------------------

load_dotenv()

tavily_api_key = os.getenv("TAVILY_API_KEY")

if not tavily_api_key:
    raise ValueError(
        "TAVILY_API_KEY is missing. Check your .env file."
    )

tavily = TavilyClient(api_key=tavily_api_key)


# --------------------------------------------------
# TOOL 1: WEB SEARCH
# --------------------------------------------------

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information.

    Returns:
        Titles, URLs, and snippets of search results.
    """

    try:
        results = tavily.search(
            query=query,
            max_results=5
        )

        search_results = results.get("results", [])

        if not search_results:
            return "No search results found."

        output = []

        for index, result in enumerate(search_results, start=1):

            title = result.get("title", "No title")
            url = result.get("url", "No URL")
            content = result.get("content", "No content")

            output.append(
                f"Result {index}\n"
                f"Title: {title}\n"
                f"URL: {url}\n"
                f"Snippet: {content[:500]}\n"
            )

        return "\n" + "\n-----\n".join(output)

    except Exception as e:
        return f"WEB_SEARCH_FAILED: {str(e)}"


# --------------------------------------------------
# TOOL 2: WEBPAGE SCRAPER
# --------------------------------------------------

@tool
def scrape_url(url: str) -> str:
    """
    Scrape readable text content from a webpage URL.

    Returns:
        SCRAPE_SUCCESS with extracted content,
        or SCRAPE_FAILED with the reason for failure.
    """

    try:

        # Send HTTP request
        response = requests.get(
            url,
            timeout=20,
            allow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                "Accept": (
                    "text/html,application/xhtml+xml,"
                    "application/xml;q=0.9,*/*;q=0.8"
                ),
                "Accept-Language": "en-US,en;q=0.9"
            }
        )

        # Handle HTTP status codes
        if response.status_code == 403:
            return (
                f"SCRAPE_FAILED | HTTP 403 Forbidden\n"
                f"URL: {url}\n"
                "The website refused the request. "
                "Try another source."
            )

        if response.status_code == 429:
            return (
                f"SCRAPE_FAILED | HTTP 429 Too Many Requests\n"
                f"URL: {url}\n"
                "The website is rate-limiting requests. "
                "Try another source."
            )

        response.raise_for_status()

        # Check whether the response contains HTML
        content_type = response.headers.get(
            "Content-Type", ""
        )

        if "html" not in content_type.lower():
            return (
                f"SCRAPE_FAILED | Unsupported content type: "
                f"{content_type}\n"
                f"URL: {url}"
            )

        # Parse webpage HTML
        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unnecessary webpage elements
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
            "button",
            "noscript"
        ]):
            tag.decompose()

        # Locate the main webpage content
        main_content = soup.find("main")

        if main_content is not None:

            # Remove navigation and metadata elements
            for tag in main_content.select(
                ".vector-toc, .mw-editsection, "
                ".navbox, .metadata"
            ):
                tag.decompose()

            extracted_text = main_content.get_text(
                separator=" ",
                strip=True
            )

        else:

            # Try article element if main is unavailable
            article = soup.find("article")

            if article is not None:

                extracted_text = article.get_text(
                    separator=" ",
                    strip=True
                )

            else:

                # Final fallback
                extracted_text = soup.get_text(
                    separator=" ",
                    strip=True
                )

        # Check extracted content
        if not extracted_text.strip():

            return (
                f"SCRAPE_FAILED | No readable content found\n"
                f"URL: {url}"
            )

        # Return successfully extracted content
        return (
            f"SCRAPE_SUCCESS | URL: {url}\n\n"
            f"{extracted_text[:8000]}"
        )

    except requests.Timeout:

        return (
            f"SCRAPE_FAILED | Request timed out\n"
            f"URL: {url}"
        )

    except requests.RequestException as e:

        return (
            f"SCRAPE_FAILED | Request error: {str(e)}\n"
            f"URL: {url}"
        )

    except Exception as e:

        return (
            f"SCRAPE_FAILED | Scraping error: {str(e)}\n"
            f"URL: {url}"
        )


# --------------------------------------------------
# TOOL TESTING
# --------------------------------------------------

if __name__ == "__main__":

    print("\n[bold cyan]===== TESTING WEB SEARCH =====[/bold cyan]\n")

    search_result = web_search.invoke({
        "query": "Artificial Intelligence in healthcare latest research"
    })

    print(search_result)

    print("\n[bold cyan]===== TESTING WEBPAGE SCRAPER =====[/bold cyan]\n")

    scraped_content = scrape_url.invoke({
        "url": "https://en.wikipedia.org/wiki/Artificial_intelligence"
    })

    print(scraped_content)

    print("\n[bold green]===== TESTING COMPLETED =====[/bold green]\n")
