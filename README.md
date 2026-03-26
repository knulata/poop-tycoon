# 💩 Poop Tycoon - Telegram Mini App

A hilarious clicker game where you tap to poop, upgrade your toilet, and compete with friends!

## Setup

### 1. Create a Telegram Bot
1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Send `/newbot` and follow the prompts
3. Save the bot token
4. Send `/setmenubutton` → select your bot → send your webapp URL

### 2. Enable Telegram Stars Payments
1. Message [@BotFather](https://t.me/BotFather)
2. Send `/mybots` → select your bot → **Payments** → **Telegram Stars**
3. Stars payments are automatically enabled for all bots

### 3. Deploy the Web App
```bash
cd poop-clicker
npx vercel --prod
```
Copy the deployment URL.

### 4. Configure & Run the Bot
```bash
pip install -r requirements.txt

export POOP_BOT_TOKEN="your_bot_token_here"
export POOP_WEBAPP_URL="https://your-app.vercel.app"

python bot.py
```

## Revenue via Telegram Stars

Premium items purchasable with Stars:
| Item | Stars | Effect |
|------|-------|--------|
| Golden Poop Mode | ⭐50 | 2x earnings for 1 hour |
| Diarrhea Power-Up | ⭐25 | 10x taps for 5 minutes |
| Diamond Toilet | ⭐200 | Permanent +500/sec |
| Poop Army | ⭐150 | Permanent +100/tap |
| Taco Bell Partnership | ⭐500 | Permanent 3x multiplier |

Telegram takes 0% commission on Stars for digital goods in mini apps.
Stars can be converted to TON cryptocurrency via Fragment.

## Game Features
- 🎮 Tap-to-poop clicker with satisfying animations
- ⚡ Combo system up to 50x
- 🍔 7 food upgrades (beans → sugar-free gummy bears)
- 🚽 6 toilet upgrades (plunger → space station toilet)
- 🏆 12 achievements
- 💤 Offline earnings
- 📲 Friend invite system
- 💾 Cloud save via Telegram CloudStorage
- 📱 Haptic feedback on supported devices
