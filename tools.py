from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import pdfplumber
import os
from rich import print
from dotenv import load_dotenv
load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query : str) -> str:
    """Search the web for recent and reliable informationon a topic. Returns Titles, URLs and snippets."""
    results = tavily.search(query=query,max_results=5)

    out=[]

    for r in results['results']:
        out.append(
            f"Title': {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"
        )
    
    return "\n-------\n".join(out)


@tool
def scrape_url(url:str) -> str:
    """Scrape and return clean text content from a given url for deeper reading."""
    try:
        resp = requests.get(url,timeout=8,headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:3000]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"
    
@tool
def extract_pdf_text(pdf_path: str) -> str:
    """Extract and return text content from a PDF file given its file path."""
    try:
        text = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        full_text = "\n\n".join(text)
        return full_text[:5000]
    except Exception as e:
        return f"Could not extract PDF text: {str(e)}"