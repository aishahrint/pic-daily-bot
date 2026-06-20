import os
import asyncio
import base64
import requests
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('BOT_TOKEN', '8895490880:AAG-oeIpsLSYMsK0-IS-pkYOsIaRFKmEWz4')
CF_WORKER_URL = "https://ai-image-generator.ai-shahrint.workers.dev/"

def generate_image(prompt: str) -> bytes | None:
    try:
        resp = requests.post(
            CF_WORKER_URL,
            json={"prompt": prompt},
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        if resp.status_code == 200:
            data = resp.json()
            return base64.b64decode(data["image"])
        logger.warning(f"CF error {resp.status_code}: {resp.text[:100]}")
        return None
    except Exception as e:
        logger.error(f"Image generation failed: {e}")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎨 *AI Image Generator Bot*\n\n"
        "Just send me any text prompt and I'll generate an image for you!\n\n"
        "*Example:*\n"
        "A cute owl in a magical library, neon lights, NFT art style\n\n"
        "Powered by FLUX.1-schnell ⚡",
        parse_mode='Markdown'
    )

async def handle_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = update.message.text.strip()
    if not prompt:
        return

    # Send loading message
    loading = await update.message.reply_text("⏳ Generating your image...")

    image_bytes = generate_image(prompt)

    await loading.delete()

    if image_bytes:
        await update.message.reply_photo(
            photo=image_bytes,
            caption=f"🎨 *{prompt[:100]}*\n\n⚡ Powered by FLUX.1-schnell via @picdailybot",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            "❌ Failed to generate image. Please try again with a different prompt."
        )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_prompt))

    logger.info("🤖 PicDaily Bot started!")
    app.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
