from crewai.tools import tool
from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup

@tool("Search Web")
def search_web_tool(query: str) -> str:
    """
    Search the web using DuckDuckGo for the given query.
    Returns a formatted string of the search results including titles, URLs, and snippets.
    This tool is helpful to find current information, references, and sources.
    """
    try:
        # Limit search results to 8 to avoid context bloat
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=8))
            if not results:
                return f"No results found for query: '{query}'"
            
            formatted_results = []
            for r in results:
                title = r.get('title', 'No Title')
                href = r.get('href', 'No URL')
                body = r.get('body', 'No Content')
                formatted_results.append(f"Title: {title}\nURL: {href}\nSnippet: {body}\n---")
            return "\n".join(formatted_results)
    except Exception as e:
        return f"Error performing search: {str(e)}"


@tool("Scrape Webpage")
def scrape_webpage_tool(url: str) -> str:
    """
    Fetch and extract main text content from a specific URL to get more detailed information
    when a search snippet is insufficient.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script, style, head, nav, footer, etc.
        for tag in soup(["script", "style", "head", "nav", "footer"]):
            tag.extract()
            
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        cleaned_text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Limit the output length to avoid context overflow
        if len(cleaned_text) > 8000:
            cleaned_text = cleaned_text[:8000] + "\n\n[Content truncated due to length limits...]"
        return cleaned_text
    except Exception as e:
        return f"Error scraping webpage: {str(e)}"
