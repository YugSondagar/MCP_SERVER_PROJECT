## Create AI Webscrapping tool

import http.client
import json
import os
import httpx
from dotenv import load_dotenv
import asyncio
from fastmcp import FastMCP

from utils import clean_html_to_txt

load_dotenv()

mcp = FastMCP("docs")

SERPER_URL = "https://google.serper.dev/search"
query = "Chroma DB"

async def search_web(query:str) -> dict|None:
    payload = json.dumps({
    "q": query , "num":2
    })
    headers = {
    'X-API-KEY': os.getenv("SERPER_API_KEY"),
    'Content-Type': 'application/json'
    }
    async with httpx.AsyncClient() as client:
        respone = await client.post(
            SERPER_URL, headers=headers, data=payload, timeout=30.0
        )
        respone.raise_for_status()
        return respone.json()
        
async def fetch_url(url:str):
    async with httpx.AsyncClient() as client:
        respone = await client.get(
            url,
            timeout=30.0
        )
        cleaned_response = clean_html_to_txt(respone.text)
        return cleaned_response

docs_urls = {
    "langchain": "https://docs.langchain.com/oss/python/langchain/overview",
    "llama-index": "https://developers.llamaindex.ai/python/framework/",
    "openai": "https://platform.openai.com/docs/overview",
    "uv": "https://docs.astral.sh/uv/",
}

@mcp.tool()
async def get_docs(query:str,library:str):
    """
    Search the latest docs for a given query and library.
    Supports langchain,openai,llama-index and uv.
    Args:
        query:The query to search for (e.g."Publish a package with uv")
        library:The library to search in (eg."uv")
    
    Returns:
        Summarized text from the docs with sorce links.

    """

    if library not in docs_urls:
        raise ValueError(f"Library {library} not supported by this tool")
    
    query = f"site:{docs_urls[library]} {query}"

    results = await search_web(query)

    if len(results['organic']) == 0:
        return "No results found"
    
    txt_parts = []
    for result in results['organic']:
        link = result.get("link","")

        raw = await fetch_url(link)
        if raw:
            labeled = f"SOURCE: {link}\n{raw}"
            txt_parts.append(labeled)
    return "\n\n".join(txt_parts)


def main():
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()