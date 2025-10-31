from typing import Optional, List, Dict, Union
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import requests
from datetime import datetime, timezone

## llamadas de secretos o se tiene con cryptografia ###
import secrets
import string
import hashlib
import os
from dotenv import load_dotenv
from collections import Counter


app = FastAPI(title="Crpyto")

#modelos de entrada o schemas#

class PriceRequest(BaseModel):
    crypto: str
    vs_currency: Optional[str] = "usd"

class MultiPriceRequest(BaseModel):
    cryptos: List[str]
    vs_currency: Optional[str] = "usd"


def get_crypto_price(crypto: str, vs_currency: str = "usd"):
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": crypto.lower(), "vs_currencies": vs_currency.lower()}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        price = data.get(crypto.lower(), {}).get(vs_currency.lower())
        if price is None:
            raise HTTPException(status_code=404, detail=f"Price for '{crypto}' not found.")
        return price
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching price: {str(e)}")

@app.post("/crypto/price")
async def get_crypto_price_endpoint(request: PriceRequest):
    """Obtiene el precio actual de una criptomoneda."""
    price = get_crypto_price(request.crypto, request.vs_currency)
    return {"crypto": request.crypto, "vs_currency": request.vs_currency, "price": price}


@app.post("/crypto/multi-price")
async def get_multiple_prices_endpoint(request: MultiPriceRequest):
    """Obtiene el precio de múltiples criptomonedas en una sola llamada."""
    try:
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": ",".join([c.lower() for c in request.cryptos]),
            "vs_currencies": request.vs_currency.lower()
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {"vs_currency": request.vs_currency, "prices": data}
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching prices: {str(e)}")


@app.get("/crypto/top10")
async def get_top10_cryptos():
    """Devuelve las 10 principales criptomonedas por capitalización."""
    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 10, "page": 1}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        top10 = [
            {"name": c["name"], "symbol": c["symbol"], "price": c["current_price"]}
            for c in data
        ]
        return {"top10": top10}
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top 10 cryptos: {str(e)}")    


if __name__ == "__main__":
    app.run()
