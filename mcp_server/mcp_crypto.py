from mcp.server.fastmcp import FastMCP
import requests
import json
import os
from datetime import datetime


BASE_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000") 

mcp = FastMCP("Crypto", host="0.0.0.0", port=8080)

@mcp.tool()
def get_cryptocurrency_price(crypto:str,vs_currency:str="usd") -> str:
    try:
        url = f"{BASE_URL}/crypto/price"
        payload = {"crypto":crypto, "vs_currency": vs_currency}
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        return f"El precio de la cripto {data['crypto']} es {data['price']} {data['vs_currency'].upper}."            
    except Exception as e:
        return f"ERROR for {crypto}: {e}"

@mcp.tool()
def get_top10_cryptos() -> str:
    """
    Llama al endpoint local /crypto/top10 para devolver el top 10 por capitalización.
    """
    try:
        url = f"{BASE_URL}/crypto/top10"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return json.dumps(data, indent=2)
    except Exception as e:
        return f"Error fetching top 10 cryptos: {e}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")