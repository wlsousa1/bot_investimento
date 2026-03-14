import requests
import yfinance as yf
import pandas as pd


# =========================
# CRIPTOMOEDAS
# =========================
def get_btc_price():
    """
    Retorna o preço atual do Bitcoin em BRL usando CoinGecko (gratuito).
    """
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin",
        "vs_currencies": "brl"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    return data["bitcoin"]["brl"]


# =========================
# AÇÕES / FIIs (B3)
# =========================
def get_stock_history(ticker: str, period: str = "6mo") -> pd.DataFrame:
    """
    Retorna histórico OHLCV de ações ou FIIs da B3 via Yahoo Finance.
    Exemplo de ticker: PETR4.SA, HGLG11.SA
    """
    asset = yf.Ticker(ticker)
    df = asset.history(period=period)

    if df.empty:
        raise ValueError(f"Sem dados para o ticker {ticker}")

    return df


# =========================
# DÓLAR (USD/BRL)
# =========================
def get_usd_brl():
    """
    Retorna o último preço de fechamento do dólar (USD/BRL).
    """
    usd = yf.Ticker("USDBRL=X")
    df = usd.history(period="5d")

    if df.empty:
        raise ValueError("Sem dados para USD/BRL")

    return df["Close"].iloc[-1]

def get_stock_price(ticker: str):
    df = get_stock_history(ticker, period="5d")
    preco_atual = df["Close"].iloc[-1]
    preco_anterior = df["Close"].iloc[-2]

    variacao = ((preco_atual - preco_anterior) / preco_anterior) * 100

    return float(preco_atual), float(variacao)
