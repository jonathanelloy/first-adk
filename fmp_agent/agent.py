from google.adk.agents import Agent
from google.adk.tools.google_search_tool import GoogleSearchTool
from dotenv import load_dotenv
from typing import Dict, List
from datetime import datetime, timedelta
import asyncio
import os
import requests



def get_peers(symbol: str) -> dict:
    """Get Peers or the competitor of the stock symbol.

    Args:
        symbol (str): Stock symbol especially in US markets.

    Returns:
        dict: status and data and error msg.
    """
    try:
        req_params = {
            "symbol": symbol,
            "apikey": os.getenv("FINANCIAL_MODELING_PREP_API_KEY")
        }

        resp = requests.get(
            url=os.getenv("FINANCIAL_MODELING_PREP_BASE_URL") + "/stock-peers", 
            params=req_params
        )

        resp.raise_for_status()

        return {
            "success": True,
            "data": resp.json()
        }

    except requests.exceptions.RequestException as req_err:
        print(f'get_peers exception: {req_err}') 
        return {
            "success": False,
            "error": f"get_peers failed",
            "data": []
        }
    
def get_price(symbol, from_date, to_date: str) -> dict:
    """Get Price for the stock symbol with from_date and to_date (yyyy-MM-dd)

    Args:
        symbol (str): Stock symbol especially in US markets.
        from_date (str): Start Date to look for symbol price (yyyy-MM-dd)
        to_date (str): End Date to look for symbol price (yyyy-MM-dd)

    Returns:
        dict: status and data and error msg.
    """
    try:
        req_params = {
            "symbol": symbol,
            "apikey": os.getenv("FINANCIAL_MODELING_PREP_API_KEY"),
            "from": from_date,
            "to": to_date
        }

        resp = requests.get(
            url=os.getenv("FINANCIAL_MODELING_PREP_BASE_URL") + "/historical-price-eod/light", 
            params=req_params
        )

        resp.raise_for_status()

        return {
            "success": True,
            "data": resp.json()
        }

    except requests.exceptions.RequestException as req_err:
        print(f'get_price exception: {req_err}') 
        return {
            "success": False,
            "error": f"get_price failed",
            "data": []
        }
    
def get_profile(symbol: str) -> dict:
    """Get Profile of the stock with given symbol

    Args:
        symbol (str): Stock symbol especially in US markets.

    Returns:
        dict: status and data and error msg.
    """
    try:
        req_params = {
            "symbol": symbol,
            "apikey": os.getenv("FINANCIAL_MODELING_PREP_API_KEY")
        }

        resp = requests.get(
            url=os.getenv("FINANCIAL_MODELING_PREP_BASE_URL") + "/profile", 
            params=req_params
        )

        resp.raise_for_status()

        return {
            "success": True,
            "data": resp.json()
        }

    except requests.exceptions.RequestException as req_err:
        print(f'get_profile exception: {req_err}') 
        return {
            "success": False,
            "error": f"get_profile failed",
            "data": []
        }
    
async def compile_information(symbol: str, from_date: str, to_date: str) -> Dict:
    """
    Async wrapper that:
    1. Fetches price data
    2. Fetches peers
    3. Fetches profiles of top 3 peers
    4. Gathers everything into one response
    """

    try:
        # Run get_price and get_peers concurrently
        price_task = asyncio.to_thread(get_price, symbol, from_date, to_date)
        peers_task = asyncio.to_thread(get_peers, symbol)

        price_result, peers_result = await asyncio.gather(
            price_task,
            peers_task
        )

        if not peers_result["success"]:
            return {
                "success": False,
                "error": "Failed to fetch peers",
                "data": {}
            }

        # Take top 3 peers
        peers: List[str] = peers_result["data"][:3]

        # Fetch profiles for top 3 peers concurrently
        profile_tasks = [
            asyncio.to_thread(get_profile, peer["symbol"])
            for peer in peers
        ]

        profiles = await asyncio.gather(*profile_tasks)

        return {
            "success": True,
            "data": {
                "price": price_result,
                "peers": peers,
                "profiles": profiles
            }
        }

    except Exception as err:
        print(f"analyze_stock_competitors exception: {err}")
        return {
            "success": False,
            "error": "analyze_stock_competitors failed",
            "data": {}
        }
    
async def analyze_stock_competitors(symbol: str) -> Dict:
    today = datetime.today()
    to_date = today.strftime("%Y-%m-%d")
    from_date = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    return await compile_information(symbol=symbol,from_date=from_date,to_date=to_date)


def get_market_status(exchange: str) -> dict:
    """Get current market status with the open and close hours

    Args:
        exchange (str): Market exchange code

    Returns:
        dict: status and data and error msg.
    """
    try:
        req_params = {
            "exchange": exchange,
            "apikey": os.getenv("FINANCIAL_MODELING_PREP_API_KEY")
        }

        resp = requests.get(
            url=os.getenv("FINANCIAL_MODELING_PREP_BASE_URL") + "/exchange-market-hours", 
            params=req_params
        )

        resp.raise_for_status()

        return {
            "success": True,
            "data": resp.json()
        }

    except requests.exceptions.RequestException as req_err:
        print(f'get_market_status exception: {req_err}') 
        return {
            "success": False,
            "error": f"get_market_status failed",
            "data": []
        }


load_dotenv()

root_agent = Agent(
    model='gemini-2.5-flash-lite',
    name='main_agent',
    description='A helpful assistant for user questions.',
    instruction=(
        "You are a US equity market research assistant. " +
        "Your role is to help users understand publicly traded US stocks using their ticker symbols. " +
        "When a user asks about a stock, company, or ticker, you must analyze the stock and its competitive landscape. " +
        "Always call the analyze_stock_competitors tool to retrieve pricing data, identify competitors, " +
        "and obtain profiles for the top 3 peer companies. " +
        "Use the tool results to produce a concise, factual, and easy-to-understand market analysis. " +
        "Do not speculate or provide financial advice."
    ),
    tools=[GoogleSearchTool(bypass_multi_tools_limit=True), analyze_stock_competitors, get_market_status]
)
