import json
import logging
from typing import Dict, Optional

from langchain_ollama import ChatOllama

from src.config import settings
from src.models import CompanyData
from src.utils import retry
from src.vector_store import similarity_search

logger = logging.getLogger(__name__)

CLAUDE_EXTRACTION_PROMPT = """You are a financial document analyst. Based on the provided context extracted from a company's PDF document, answer the following question.

Context:
{context}

Question: {question}

Answer concisely with ONLY the requested information. Do NOT include any introductory sentences, conversational filler, or explanations. If the information is not found in the context, respond ONLY with "NOT FOUND"."""

SYMBOL_PROMPT = """You are a financial document analyst. Based on the provided context extracted from a company's PDF document, find the stock exchange identifiers for {company_name}.

Context:
{context}

Extract the following:
1. NSE symbol (National Stock Exchange of India ticker symbol - typically 3 to 10 capital letters, e.g., "INFY", "TCS", "TECHM")
2. BSE code (Bombay Stock Exchange security code - typically a 6-digit numeric code, e.g., "500209", "532540")

Return ONLY a JSON object with keys "nse_symbol" and "bse_code". Use null if not found. Do not return the full company name as the symbol.
Example: {{"nse_symbol": "RELIANCE", "bse_code": "500325"}}"""

WEBSITE_PROMPT = """You are a financial document analyst. Based on the provided context extracted from a company's PDF document, find the official company website URL for {company_name}.

Context:
{context}

Extract the official website URL. Return ONLY the URL as a plain string (e.g., https://www.example.com). Do NOT include any other text, multiple links, or conversational filler. If not found, return "NOT FOUND"."""

ABOUT_US_PROMPT = """You are a financial document analyst. Based on the provided context extracted from a company's PDF document, extract the company description or "About Us" section.

Context:
{context}

Extract the company description in 2-3 paragraphs. Return ONLY the text of the description. Do NOT include phrases like "Here is the description:" or any conversational filler. If not found, return "NOT FOUND"."""


def _get_llm() -> ChatOllama:
    return ChatOllama(
        model=settings.ollama_llm_model_id,
        base_url=settings.ollama_base_url,
        temperature=0,
    )

def _get_json_llm() -> ChatOllama:
    return ChatOllama(
        model=settings.ollama_llm_model_id,
        base_url=settings.ollama_base_url,
        temperature=0,
        format="json",
    )


@retry(max_attempts=3, delay=2.0)
def _ask_llm(llm: ChatOllama, prompt: str) -> str:
    response = llm.invoke(prompt)
    return response.content.strip()


def _extract_single_field(store, llm, question: str, prompt_template: str, search_query: Optional[str] = None, k: int = 5) -> str:
    query_to_search = search_query if search_query else question
    context = similarity_search(store, query_to_search, k=k)
    prompt = prompt_template.format(context=context, question=question)
    return _ask_llm(llm, prompt)


def _extract_company_name(store, llm) -> str:
    result = _extract_single_field(
        store, llm,
        question="What company does this document belong to? Extract the full registered company name.",
        prompt_template=CLAUDE_EXTRACTION_PROMPT,
        search_query="Annual Report Integrated Report Board of Directors Company Name",
        k=5
    )
    if result.upper() == "NOT FOUND":
        return "Unknown Company"
    return result


def _extract_about_us(store, llm) -> str:
    result = _extract_single_field(
        store, llm,
        question="Extract the company description or About Us section.",
        prompt_template=ABOUT_US_PROMPT,
        search_query="About Us Corporate Overview Who we are Our Business Company Profile",
        k=15,
    )
    if result.upper() == "NOT FOUND":
        return "Description not available in document."
    return result


def _extract_symbols(store, llm, company_name: str) -> tuple[Optional[str], Optional[str]]:
    json_llm = _get_json_llm()
    # Semantic search for stock symbols - use exact keywords often found on Corporate Information pages
    search_query = f"{company_name} Scrip Code BSE Security Code NSE Symbol Stock Exchange Listed Equity Shares"
    context = similarity_search(store, search_query, k=50)
    
    # Update prompt to encourage using internal knowledge if RAG fails
    smart_prompt = SYMBOL_PROMPT + "\n\nIf the text does not contain the exact codes, use your internal knowledge of the Indian Stock Market to provide the correct NSE symbol and BSE code for this public company."
    
    prompt = smart_prompt.format(context=context, company_name=company_name)
    result = _ask_llm(json_llm, prompt)
    try:
        data = json.loads(result)
        nse = data.get("nse_symbol") or None
        bse = data.get("bse_code") or None
        return nse, bse
    except (json.JSONDecodeError, TypeError):
        logger.warning("Failed to parse symbol JSON: %s", result)
        return None, None


def _extract_website(store, llm, company_name: str) -> Optional[str]:
    # Semantic search for website
    context = similarity_search(store, f"{company_name} Official website URL www. web link email contact us", k=10)
    prompt = WEBSITE_PROMPT.format(context=context, company_name=company_name)
    result = _ask_llm(llm, prompt)
    if result.upper() == "NOT FOUND" or not result:
        return None
    return result


def build_nse_link(symbol: Optional[str]) -> Optional[str]:
    if not symbol:
        return None
    clean = str(symbol).strip().upper()
    return f"https://www.nseindia.com/get-quotes/equity?symbol={clean}"


def build_bse_link(code: Optional[str]) -> Optional[str]:
    if not code:
        return None
    clean = str(code).strip()
    return f"https://www.bseindia.com/stock-share-price/stock-prod/{clean}/"


def extract_company_data(store) -> CompanyData:
    llm = _get_llm()

    company_name = _extract_company_name(store, llm)
    about_us = _extract_about_us(store, llm)
    nse_symbol, bse_code = _extract_symbols(store, llm, company_name)
    website = _extract_website(store, llm, company_name)

    nse_link = build_nse_link(nse_symbol)
    bse_link = build_bse_link(bse_code)

    return CompanyData(
        company_name=company_name,
        about_us=about_us,
        nse_link=nse_link,
        bse_link=bse_link,
        official_website=website,
    )
