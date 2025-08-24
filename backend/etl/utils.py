import aiohttp
from bs4 import BeautifulSoup
from typing import Optional
from tenacity import retry, stop_after_attempt, wait_exponential

HEADERS = {"User-Agent": "FoundryScout/0.1 (+https://example.com)"}

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
async def fetch_text(url: str, timeout: int = 20) -> Optional[str]:
    async with aiohttp.ClientSession(headers=HEADERS) as session:
        async with session.get(url, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            return await resp.text()

def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text(" ", strip=True)
