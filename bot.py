import os
import threading
from flask import Flask
import openai
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")

app_flask = Flask(__name__)

@app_flask.route("/")
def health():
    return "OK"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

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

client = openai.OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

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

def main():
    # Flask в фоне
    threading.Thread(target=run_flask, daemon=True).start()
    # Бот в основном потоке — polling
    tg_app = Application.builder().token(TELEGRAM_TOKEN).build()
    tg_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    tg_app.run_polling()

if __name__ == "__main__":
    main()
