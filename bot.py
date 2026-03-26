"""
Poop Tycoon - Telegram Mini App Bot
====================================
Handles:
- /start command with welcome message
- Telegram Stars invoices & payments
- Web app button to launch the game
"""

import os
import json
import logging
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    LabeledPrice, WebAppInfo
)
from telegram.ext import (
    Application, CommandHandler, PreCheckoutQueryHandler,
    MessageHandler, CallbackQueryHandler, filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
BOT_TOKEN = os.environ.get("POOP_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
WEBAPP_URL = os.environ.get("POOP_WEBAPP_URL", "https://your-app.vercel.app")

# Premium items purchasable with Telegram Stars
PREMIUM_ITEMS = {
    "golden_poop": {
        "title": "Golden Poop Mode ✨💩",
        "description": "2x all earnings for 1 hour! Everything you touch turns to gold... poop.",
        "price": 50,
    },
    "diarrhea": {
        "title": "Diarrhea Power-Up 💨💩",
        "description": "10x tap power for 5 minutes! Warning: virtual side effects may include uncontrollable laughter.",
        "price": 25,
    },
    "diamond_toilet": {
        "title": "Diamond Toilet 💎🚽",
        "description": "The most luxurious throne ever crafted. Permanent +500 poops/sec!",
        "price": 200,
    },
    "poop_army": {
        "title": "Poop Army 💩💩💩",
        "description": "Summon an army of mini poops! Permanent +100 per tap!",
        "price": 150,
    },
    "taco_bell": {
        "title": "Taco Bell Partnership 🔔💩",
        "description": "Official sponsorship! Permanent 3x multiplier on EVERYTHING!",
        "price": 500,
    },
}


async def start(update: Update, context):
    """Welcome message with play button."""
    user = update.effective_user
    welcome = (
        f"Hey {user.first_name}! 👋💩\n\n"
        "Welcome to **Poop Tycoon** — the world's #1 pooping clicker game!\n\n"
        "🚽 Tap to poop\n"
        "🍔 Eat spicy food for more power\n"
        "💎 Upgrade your toilet\n"
        "⭐ Buy premium items with Telegram Stars\n"
        "🏆 Compete with friends\n\n"
        "Hit the button below to start your journey to poop greatness! 💩👑"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🚽 Play Poop Tycoon!",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )],
        [InlineKeyboardButton("📲 Invite Friends", switch_inline_query="Join me in Poop Tycoon! 💩")],
    ])

    await update.message.reply_text(
        welcome,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


async def buy_command(update: Update, context):
    """Show premium shop as inline buttons."""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            f"{item['title']} — ⭐{item['price']}",
            callback_data=f"buy_{item_id}"
        )]
        for item_id, item in PREMIUM_ITEMS.items()
    ])

    await update.message.reply_text(
        "⭐ **Premium Shop** ⭐\n\n"
        "Boost your pooping power with Telegram Stars!\n"
        "Tap an item to purchase:",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


async def handle_buy_callback(update: Update, context):
    """Handle premium item purchase."""
    query = update.callback_query
    await query.answer()

    item_id = query.data.replace("buy_", "")
    if item_id not in PREMIUM_ITEMS:
        await query.edit_message_text("Item not found! 😢")
        return

    item = PREMIUM_ITEMS[item_id]

    # Send Telegram Stars invoice
    await context.bot.send_invoice(
        chat_id=query.from_user.id,
        title=item["title"],
        description=item["description"],
        payload=json.dumps({"item_id": item_id, "user_id": query.from_user.id}),
        currency="XTR",  # Telegram Stars currency code
        prices=[LabeledPrice(label=item["title"], amount=item["price"])],
    )


async def pre_checkout(update: Update, context):
    """Approve the payment (always approve for digital goods)."""
    query = update.pre_checkout_query
    await query.answer(ok=True)


async def successful_payment(update: Update, context):
    """Handle successful Telegram Stars payment."""
    payment = update.message.successful_payment
    payload = json.loads(payment.invoice_payload)
    item_id = payload.get("item_id", "unknown")
    user = update.effective_user

    item = PREMIUM_ITEMS.get(item_id, {})
    item_name = item.get("title", "Unknown Item")

    logger.info(
        f"Payment received: {user.id} ({user.first_name}) bought {item_name} "
        f"for {payment.total_amount} Stars"
    )

    # Funny confirmation messages
    confirmations = {
        "golden_poop": "✨💩 GOLDEN POOP MODE ACTIVATED! Everything you poop turns to gold for the next hour!",
        "diarrhea": "💨💩 OH NO... OH YES! DIARRHEA POWER ACTIVATED! 10x taps for 5 minutes! Hold on tight!",
        "diamond_toilet": "💎🚽 A DIAMOND TOILET has been installed in your bathroom! +500 poops/sec FOREVER! Your plumber is confused but impressed.",
        "poop_army": "💩💩💩 THE POOP ARMY HAS ARRIVED! 100 tiny poops now work for you on every tap! They're small but mighty!",
        "taco_bell": "🔔💩 TACO BELL PARTNERSHIP SIGNED! 3x EVERYTHING! Your intestines have entered a legally binding agreement!",
    }

    msg = confirmations.get(item_id, f"✅ {item_name} purchased! Open the game to use it!")

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🚽 Back to Pooping!",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )],
    ])

    await update.message.reply_text(msg, reply_markup=keyboard)


async def help_command(update: Update, context):
    """Help text."""
    await update.message.reply_text(
        "💩 **Poop Tycoon Help** 💩\n\n"
        "🎮 **How to Play:**\n"
        "Tap the character to poop and earn coins!\n\n"
        "🍔 **Food Upgrades:**\n"
        "Buy spicy foods to increase coins per tap\n\n"
        "🚽 **Toilet Upgrades:**\n"
        "Better toilets = automatic pooping!\n\n"
        "⚡ **Combo System:**\n"
        "Tap fast to build combos up to 50x!\n\n"
        "⭐ **Premium Items:**\n"
        "Use /buy to spend Telegram Stars\n\n"
        "📲 **Invite Friends:**\n"
        "Get 500 coins per friend who joins!\n\n"
        "💾 **Progress saves automatically!**",
        parse_mode="Markdown",
    )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("buy", buy_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(handle_buy_callback, pattern="^buy_"))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

    logger.info("🚽 Poop Tycoon Bot is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
