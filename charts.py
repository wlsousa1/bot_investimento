import matplotlib.pyplot as plt
import pandas_ta as ta
import os


def gerar_grafico(df, ticker):
    """
    Gera gráfico de Preço + RSI e salva como imagem.
    Retorna o caminho do arquivo gerado.
    """

    df = df.copy()

    # Calcula RSI
    df["RSI"] = ta.rsi(df["Close"], length=14)

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10, 6), sharex=True,
        gridspec_kw={"height_ratios": [3, 1]}
    )

    # Gráfico de preço
    ax1.plot(df.index, df["Close"], label="Preço")
    ax1.set_title(f"{ticker} — Preço")
    ax1.grid(True)

    # Gráfico RSI
    ax2.plot(df.index, df["RSI"], label="RSI")
    ax2.axhline(70)
    ax2.axhline(30)
    ax2.set_title("RSI (14)")
    ax2.grid(True)

    plt.tight_layout()

    # Salva imagem
    filename = f"grafico_{ticker.replace('.', '_')}.png"
    plt.savefig(filename)
    plt.close()

    return os.path.abspath(filename)
