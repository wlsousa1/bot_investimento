import pandas as pd
import pandas_ta as ta


def check_rsi(df: pd.DataFrame, length: int = 14):
    """
    Calcula RSI e verifica se o ativo está sobrecomprado ou sobrevendido.

    Retorna:
        status (str | None)
        rsi (float)
    """
    if "Close" not in df.columns:
        raise ValueError("DataFrame não possui coluna 'Close'")

    df = df.copy()
    df["RSI"] = ta.rsi(df["Close"], length=length)

    rsi = df["RSI"].iloc[-1]

    if rsi < 30:
        return "📉 Sobrevendido", rsi

    if rsi > 70:
        return "📈 Sobrecomprado", rsi

    return None, rsi
