"""
Poop Tycoon - Telegram Mini App Bot
====================================
Handles:
- /start with welcome + referral tracking
- /buy premium shop
- Telegram Stars invoices & payments
- Poop attacks between players
- Leaderboard shame notifications
"""

import os
import json
import logging
import random
from datetime import datetime, timedelta
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    LabeledPrice, WebAppInfo
)
from telegram.ext import (
    Application, CommandHandler, PreCheckoutQueryHandler,
    MessageHandler, CallbackQueryHandler, filters, ContextTypes
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("POOP_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
WEBAPP_URL = os.environ.get("POOP_WEBAPP_URL", "https://poop-clicker-two.vercel.app")

# In-memory store (use Redis/DB in production)
players = {}  # user_id -> {score, coins, level, referrer, last_seen}
referrals = {}  # user_id -> [referred_user_ids]

STAR_ITEMS = {
    "golden_poop":    {"title": "Golden Poop Mode ✨💩", "desc": "2x all earnings for 1 hour!", "price": 50},
    "diarrhea":       {"title": "Diarrhea Power-Up 💨💩", "desc": "10x taps for 5 minutes!", "price": 25},
    "diamond_toilet":  {"title": "Diamond Toilet 💎🚽", "desc": "Permanent +500/sec!", "price": 200},
    "poop_army":      {"title": "Poop Army 💩💩💩", "desc": "Permanent +100/tap!", "price": 150},
    "taco_bell":      {"title": "Taco Bell Partnership 🔔💩", "desc": "Permanent 3x multiplier!", "price": 500},
    "energy_refill":  {"title": "Energy Refill ⚡", "desc": "Full energy recharge!", "price": 50},
    "remove_ads":     {"title": "Remove Ads 📢", "desc": "No more ads forever!", "price": 30},
    "gacha_pull":     {"title": "Gacha Pull 🎰", "desc": "Pull for a rare toilet!", "price": 10},
    "gacha_10pull":   {"title": "10x Gacha Pull 🎰🎰", "desc": "10 pulls, guaranteed rare+!", "price": 90},
    "bp_premium":     {"title": "Premium Battle Pass 🎖️", "desc": "Unlock premium rewards all season!", "price": 100},
}

SHAME_MESSAGES = [
    "😱 Your friend {name} just passed you on the leaderboard! Are you going to take that?",
    "💩 {name} has pooped {score} times today. You? Embarrassingly less.",
    "🚽 {name} just bought the Diamond Toilet. Meanwhile you're still using a wooden outhouse...",
    "👑 {name} reached Level {level}! You're falling behind!",
    "🔥 {name} is on a {streak}-day streak. Where's YOUR commitment?",
]

ATTACK_MESSAGES = [
    "💩💥 {attacker} just POOPED ON YOU! Open the app to clean up!",
    "🚽💣 INCOMING! {attacker} dropped a massive one on you!",
    "💨💩 {attacker} sent you a stinky surprise! Revenge?",
    "🎯💩 Direct hit! {attacker} pooped right on your head!",
    "☢️💩 NUCLEAR POOP from {attacker}! Your screen needs cleaning!",
]

COMEBACK_MESSAGES = [
    "💩 Your toilet misses you... Come back to Poop Tycoon!",
    "🚽 Your poop army is waiting for orders, commander!",
    "💨 Your toilet is getting cold... warm it up!",
    "🪠 {streak}-day streak at risk! Don't let it die!",
    "💎 Your toilet is collecting dust... come poop!",
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message with referral tracking."""
    user = update.effective_user
    user_id = str(user.id)

    # Track referral
    if context.args and context.args[0].startswith('ref_'):
        referrer_id = context.args[0].replace('ref_', '')
        if referrer_id != user_id and user_id not in players:
            referrals.setdefault(referrer_id, []).append(user_id)
            # Notify referrer
            try:
                await context.bot.send_message(
                    chat_id=int(referrer_id),
                    text=f"📲 {user.first_name} joined from your invite! +500 coins + 5% of their earnings forever! 💰",
                )
            except Exception:
                pass

    # Track player
    players[user_id] = {
        'name': user.first_name,
        'score': 0, 'level': 1, 'streak': 0,
        'last_seen': datetime.now().isoformat(),
    }

    # Handle attack start
    if context.args and context.args[0] == 'attack':
        await update.message.reply_text(
            "💩💥 Someone pooped on you! Open the game to clean up and get revenge!\n\n"
            "Pro tip: cleaning up earns you coins! 💰",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🧹 Clean Up & Revenge!", web_app=WebAppInfo(url=WEBAPP_URL))
            ]]),
        )
        return

    welcome = (
        f"{'🔥' if random.random() > 0.5 else '💩'} Hey {user.first_name}!\n\n"
        "Welcome to **Poop Tycoon** — the #1 toilet game on Telegram!\n\n"
        "🚽 Tap to poop & earn coins\n"
        "🍔 Eat spicy food for more power\n"
        "🎰 Pull rare toilets from the Gacha\n"
        "🎖️ Complete the Battle Pass\n"
        "⚔️ Poop attack your friends\n"
        "⭐ Buy premium items with Stars\n"
        "♻️ Prestige for permanent multipliers\n\n"
        "Hit Play to start your poop empire! 💩👑"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🚽 Play Poop Tycoon!", web_app=WebAppInfo(url=WEBAPP_URL))],
        [InlineKeyboardButton("🛒 Premium Shop", callback_data="show_shop"),
         InlineKeyboardButton("📲 Invite +500💰", switch_inline_query="Join me in Poop Tycoon! 💩")],
    ])

    await update.message.reply_text(welcome, parse_mode="Markdown", reply_markup=keyboard)


async def show_shop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show premium shop."""
    query = update.callback_query
    await query.answer()

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{v['title']} — ⭐{v['price']}", callback_data=f"buy_{k}")]
        for k, v in STAR_ITEMS.items()
    ])

    await query.edit_message_text(
        "⭐ **Premium Shop** ⭐\n\n"
        "Boost your pooping power with Telegram Stars!\n\n"
        "💎 Diamond Toilet — Only 500 left! 🔥\n"
        "🔔 Taco Bell Partnership — Only 100 left! 🔥\n",
        parse_mode="Markdown", reply_markup=keyboard,
    )


async def handle_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    item_id = query.data.replace("buy_", "")
    if item_id not in STAR_ITEMS:
        await query.edit_message_text("Item not found! 😢")
        return

    item = STAR_ITEMS[item_id]

    await context.bot.send_invoice(
        chat_id=query.from_user.id,
        title=item["title"],
        description=item["desc"],
        payload=json.dumps({"item_id": item_id, "user_id": query.from_user.id}),
        currency="XTR",
        prices=[LabeledPrice(label=item["title"], amount=item["price"])],
    )


async def pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)


async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    payload = json.loads(payment.invoice_payload)
    item_id = payload.get("item_id", "unknown")
    user = update.effective_user

    logger.info(f"💰 {user.first_name} bought {item_id} for {payment.total_amount} Stars")

    responses = {
        "golden_poop": "✨💩 GOLDEN MODE ON! Everything turns to gold poop!",
        "diarrhea": "💨💩 DIARRHEA ACTIVATED! Hold on to your seat!",
        "diamond_toilet": "💎🚽 Diamond Toilet installed! Your plumber is shook!",
        "poop_army": "💩💩💩 THE POOP ARMY MARCHES! 100 tiny warriors!",
        "taco_bell": "🔔💩 TACO BELL DEAL SIGNED! 3x EVERYTHING! Your intestines have lawyered up!",
        "energy_refill": "⚡ FULLY CHARGED! Time to poop!",
        "remove_ads": "📢 Ads removed! Pure, uninterrupted pooping!",
        "gacha_pull": "🎰 Open the game to see your new toilet!",
        "gacha_10pull": "🎰🎰 10 toilets incoming! Open the game!",
        "bp_premium": "🎖️ PREMIUM PASS UNLOCKED! So many rewards to claim!",
    }

    msg = responses.get(item_id, f"✅ Purchased! Open the game to use it!")

    await update.message.reply_text(
        msg,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🚽 Back to Pooping!", web_app=WebAppInfo(url=WEBAPP_URL))
        ]]),
    )


async def send_shame_notifications(context: ContextTypes.DEFAULT_TYPE):
    """Periodic job: shame inactive players."""
    now = datetime.now()
    for uid, data in list(players.items()):
        last = datetime.fromisoformat(data.get('last_seen', now.isoformat()))
        hours_away = (now - last).total_seconds() / 3600

        if hours_away > 24:
            msg = random.choice(COMEBACK_MESSAGES).format(streak=data.get('streak', 0))
            try:
                await context.bot.send_message(
                    chat_id=int(uid), text=msg,
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🚽 Come Back!", web_app=WebAppInfo(url=WEBAPP_URL))
                    ]]),
                )
            except Exception:
                pass


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💩 **Poop Tycoon** 💩\n\n"
        "🎮 Tap to poop & earn coins\n"
        "⚡ Energy: 500 taps, refills over time\n"
        "🔥 Daily streak: don't break it!\n"
        "🍔 Food upgrades: +coins/tap\n"
        "🚽 Toilet upgrades: +coins/sec\n"
        "🎰 Gacha: pull rare toilets (⭐10/pull)\n"
        "🎖️ Battle Pass: free & premium tracks\n"
        "⚔️ Poop Attack: send 💩 to friends!\n"
        "♻️ Prestige at Lv50: permanent multiplier\n"
        "🎁 Mystery Box: every 100 taps\n"
        "⭐ /buy — Premium shop\n\n"
        "💾 Progress saves automatically!",
        parse_mode="Markdown",
    )


async def buy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{v['title']} — ⭐{v['price']}", callback_data=f"buy_{k}")]
        for k, v in STAR_ITEMS.items()
    ])
    await update.message.reply_text(
        "⭐ **Premium Shop** ⭐\nTap to buy with Telegram Stars!",
        parse_mode="Markdown", reply_markup=keyboard,
    )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("buy", buy_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(show_shop, pattern="^show_shop$"))
    app.add_handler(CallbackQueryHandler(handle_buy, pattern="^buy_"))
    app.add_handler(PreCheckoutQueryHandler(pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

    # Shame notifications every 6 hours
    app.job_queue.run_repeating(send_shame_notifications, interval=21600, first=3600)

    logger.info("🚽 Poop Tycoon Bot is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
