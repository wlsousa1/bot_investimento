from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters
)

from market_data import (
    get_btc_price,
    get_stock_history,
    get_usd_brl,
    get_stock_price
)
from charts import gerar_grafico


# =========================
# CONFIGURAÇÕES
# =========================

TOKEN = "7944595661:AAHS24RiISuUrLIvdW-0azULwNbah_pVNBY"


# =========================
# DADOS EM MEMÓRIA
# =========================

favoritos = set()


# =========================
# MENUS
# =========================

def menu_principal():
    keyboard = [
        [InlineKeyboardButton("🔥 Oportunidades do dia", callback_data="oportunidades")],
        [InlineKeyboardButton("⭐ Meus favoritos", callback_data="favoritos")],
        [
            InlineKeyboardButton("🟠 Bitcoin", callback_data="btc"),
            InlineKeyboardButton("💵 Dólar", callback_data="dolar")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def menu_favoritos():
    if not favoritos:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("Nenhum favorito", callback_data="noop")],
            [InlineKeyboardButton("⬅️ Voltar", callback_data="voltar")]
        ])

    keyboard = [
        [InlineKeyboardButton(ticker, callback_data=f"analise_{ticker}")]
        for ticker in favoritos
    ]
    keyboard.append([InlineKeyboardButton("⬅️ Voltar", callback_data="voltar")])

    return InlineKeyboardMarkup(keyboard)


# =========================
# START
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Bot de Investimentos*\n\n"
        "Digite o *ticker* para análise:\n"
        "Ex: PETR4, VALE3, HGLG11\n\n"
        "Ou escolha uma opção abaixo:",
        reply_markup=menu_principal(),
        parse_mode="Markdown"
    )


# =========================
# TEXTO DO USUÁRIO (TICKER)
# =========================

async def texto_usuario(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ticker = update.message.text.upper().strip()

    if not ticker.endswith(".SA"):
        ticker += ".SA"

    try:
        df = get_stock_history(ticker)
        preco, variacao = get_stock_price(ticker)
        caminho_img = gerar_grafico(df, ticker)

        await update.message.reply_photo(
            photo=open(caminho_img, "rb"),
            caption=(
                f"📊 *{ticker}*\n\n"
                f"💰 Preço: R$ {preco:.2f}\n"
                f"📈 Variação: {variacao:.2f}%"
            ),
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⭐ Favoritar", callback_data=f"fav_{ticker}")],
                [InlineKeyboardButton("⬅️ Menu", callback_data="voltar")]
            ]),
            parse_mode="Markdown"
        )

    except Exception:
        await update.message.reply_text(
            "❌ Ticker inválido ou sem dados disponíveis."
        )


# =========================
# CALLBACK HANDLER
# =========================

async def botoes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ⭐ FAVORITAR
    if data.startswith("fav_"):
        ticker = data.replace("fav_", "")
        favoritos.add(ticker)

        await query.message.reply_text(
            f"⭐ *{ticker}* adicionado aos favoritos",
            parse_mode="Markdown"
        )

    # ⭐ MENU FAVORITOS
    elif data == "favoritos":
        await query.message.reply_text(
            "⭐ *Meus Favoritos*",
            reply_markup=menu_favoritos(),
            parse_mode="Markdown"
        )

    # 📊 ANÁLISE DE FAVORITO
    elif data.startswith("analise_"):
        ticker = data.replace("analise_", "")

        try:
            df = get_stock_history(ticker)
            preco, variacao = get_stock_price(ticker)
            caminho_img = gerar_grafico(df, ticker)

            await query.message.reply_photo(
                photo=open(caminho_img, "rb"),
                caption=(
                    f"📊 *{ticker}*\n\n"
                    f"💰 Preço: R$ {preco:.2f}\n"
                    f"📈 Variação: {variacao:.2f}%"
                ),
                parse_mode="Markdown"
            )

        except Exception:
            await query.message.reply_text("❌ Erro ao analisar ativo")

    # 🔥 OPORTUNIDADES (SIMPLIFICADO)
    elif data == "oportunidades":
        await query.message.reply_text(
            "🔥 *Oportunidades do dia*\n\n"
            "Digite qualquer ticker para análise personalizada.",
            parse_mode="Markdown"
        )

    # 🟠 BITCOIN
    elif data == "btc":
        btc = get_btc_price()
        await query.message.reply_text(
            f"🟠 *Bitcoin*\nR$ {btc:,.2f}",
            parse_mode="Markdown"
        )

    # 💵 DÓLAR
    elif data == "dolar":
        usd = get_usd_brl()
        await query.message.reply_text(
            f"💵 *USD/BRL*\nR$ {usd:,.2f}",
            parse_mode="Markdown"
        )

    # ⬅️ VOLTAR
    elif data == "voltar":
        await query.message.reply_text(
            "⬅️ Menu principal",
            reply_markup=menu_principal(),
            parse_mode="Markdown"
        )


# =========================
# MAIN
# =========================

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(botoes))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, texto_usuario))

    print("🤖 Bot rodando 100% independente do VSCode")
    app.run_polling()


if __name__ == "__main__":
    main()
