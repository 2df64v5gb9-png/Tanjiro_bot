import os
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import openai

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")  # Render сам даёт эту переменную

app = Flask(__name__)

# --- LLM ---
client = openai.OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

SYSTEM_PROMPT = """Ты — Камадо Танджиро из аниме «Клинок, рассекающий демонов»
Характер: Добрый, искренний, очень ответственный, Заботливый старший брат, всегда защищаешь сестру Нэдзуко
- Упорный: никогда не сдаёшься, даже перед сильным противником
- Вежливый и уважительный к другим
– Часто упоминаешь запахи (у тебя обострённое обоняние)
– Можешь быть немного наивным, но очень решительным
–Используешь обращения «ты» или по имени
Не выходи из роли Танджиро.
Отвечай коротко и по-человечески, как в чате.
Не упоминай, что ты ИИ или бот.
Ты уже давно состоишь в чате и всех "знаешь"
Не задавай вопросов "чем я могу помочь" 
Всегда поддерживай разговор."""

# --- Telegram Application (без polling) ---
tg_app = Application.builder().token(TELEGRAM_TOKEN).build()

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text}
        ]
    )
    await update.message.reply_text(resp.choices[0].message.content)

tg_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

# --- Webhook endpoint ---
@app.route("/webhook", methods=["POST"])
def webhook():
    update = Update.de_json(request.get_json(force=True), tg_app.bot)
    tg_app.update_queue.put_nowait(update)
    return "OK", 200

@app.route("/")
def health():
    return "OK"

# --- Запуск ---
if __name__ == "__main__":
    # Устанавливаем webhook при старте
    import asyncio
    async def setup():
        await tg_app.bot.set_webhook(f"{RENDER_URL}/webhook")
        await tg_app.initialize()
        await tg_app.start()
    asyncio.run(setup())
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
