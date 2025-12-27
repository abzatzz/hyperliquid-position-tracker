# Hyperliquid Position Tracker

Real-time position and order monitoring system for Hyperliquid exchange traders with Telegram notifications.

![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-blue)
![Status](https://img.shields.io/badge/status-production-green)

---

## 🎯 Overview

Hyperliquid Position Tracker monitors multiple trader wallets on Hyperliquid perpetual futures exchange, detecting position changes and broadcasting real-time notifications via Telegram.

### Key Features

- 📊 **Position Tracking** — Monitor LONG/SHORT positions across multiple wallets
- 📈 **Size Change Detection** — Alerts when position size increases or decreases
- 🎯 **Order Monitoring** — Track limit orders, stop-losses, and take-profits
- 💰 **PnL Tracking** — Display entry price, unrealized and realized PnL
- 📱 **Telegram Notifications** — Instant alerts to your Telegram group
- 💾 **Persistent Storage** — SQLite database with complete change history
- ⏱ **Configurable Polling** — Adjustable check interval (default: 60 sec)
- 🔄 **Auto-Recovery** — Graceful handling of API errors and reconnections

---

## 📊 Use Cases

- Copy trading signal generation
- Whale wallet monitoring
- Portfolio tracking for multiple accounts
- Trading activity audit trail

---

## 🏗️ Architecture

### Tech Stack

- **Python 3.10+** — Core application
- **SQLite** — Local persistent storage
- **aiohttp** — Async HTTP client for Hyperliquid API
- **python-telegram-bot** — Telegram notifications
- **asyncio** — Concurrent task management

### Project Structure

```
hyperliquid_tracker/
├── main.py                 # Entry point
├── config.py               # Configuration (gitignored)
├── config.example.py       # Configuration template
├── tracker.py              # Core tracking logic
├── hyperliquid_api.py      # Hyperliquid API client
├── telegram_bot.py         # Telegram notification service
├── storage.py              # SQLite storage layer
├── requirements.txt        # Dependencies
├── tracker.log             # Logs (auto-created)
└── tracker_data.db         # Database (auto-created)
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Telegram Bot Token
- Trader wallet addresses to monitor

### Installation

```bash
# 1. Clone repository
git clone https://github.com/abzatzz/hyperliquid-position-tracker.git
cd hyperliquid-position-tracker

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure application
cp config.example.py config.py
# Edit config.py with your settings

# 5. Run
python main.py
```

---

## ⚙️ Configuration

### config.py

```python
# Telegram Settings
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "-1001234567890"  # Group ID (negative number)

# Trader Addresses to Monitor
TRADER_ADDRESSES = [
    "0xc2a30212a8DdAc9e123944d6e29FADdCe994E5f2",
    "0x1234567890abcdef1234567890abcdef12345678",
]

# Polling Settings
POLLING_INTERVAL = 60  # seconds

# Notification Filters
NOTIFY_NEW_POSITION = True
NOTIFY_CLOSED_POSITION = True
NOTIFY_POSITION_SIZE_CHANGE = True
NOTIFY_NEW_ORDER = True
NOTIFY_CANCELLED_ORDER = True

MIN_POSITION_CHANGE_PERCENT = 5.0  # Minimum change to trigger notification
```

### Getting Telegram Credentials

1. **Create Bot**: Message [@BotFather](https://t.me/botfather) → `/newbot`
2. **Get Token**: Save the token provided
3. **Create Group**: Add bot to your Telegram group
4. **Get Chat ID**: 
   ```
   https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
   ```
   Find `"chat": {"id": -1001234567890}` in response

---

## 📱 Notification Examples

### New Position
```
🔔 NEW POSITION
Trader: 0xc2a3...E5f2
━━━━━━━━━━━━━━━━━━━
📊 Asset: BTC
🟢 Side: LONG
💰 Size: 1.5000
📍 Entry: $45,000.00
💵 Value: $67,500.00
⚡️ Leverage: 5x (cross)
🔗 Profile
```

### Position Closed
```
❌ POSITION CLOSED
Trader: 0xc2a3...E5f2
━━━━━━━━━━━━━━━━━━━
📊 Asset: ETH
🔴 Was: SHORT 10.0000
💚 PnL: $2,500.00 (+3.70%)
🔗 Profile
```

### Position Size Change
```
📋 POSITION CHANGED
Trader: 0xc2a3...E5f2
━━━━━━━━━━━━━━━━━━━
📊 Asset: SOL
🔼 Size: 100.0000 → 150.0000 (+50.00%)
📍 Avg Price: $150.00 → $155.00
🔗 Profile
```

---

## 🖥️ Deployment

### Linux (systemd)

Create `/etc/systemd/system/hyperliquid-tracker.service`:
```ini
[Unit]
Description=Hyperliquid Position Tracker
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/hyperliquid-tracker
ExecStart=/path/to/hyperliquid-tracker/.venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
systemctl enable hyperliquid-tracker
systemctl start hyperliquid-tracker
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create task with trigger "At logon"
3. Action: Run `pythonw.exe` with argument `C:\path\to\main.py`

---

## 🔧 API Reference

### Hyperliquid API Endpoint

```
POST https://api.hyperliquid.xyz/info
```

**Get Positions:**
```json
{
  "type": "clearinghouseState",
  "user": "0xc2a30212a8DdAc9e123944d6e29FADdCe994E5f2"
}
```

**Get Open Orders:**
```json
{
  "type": "openOrders",
  "user": "0xc2a30212a8DdAc9e123944d6e29FADdCe994E5f2"
}
```

---

## 📈 Rate Limits

Hyperliquid API has rate limits. Recommendations:
- Minimum polling interval: 30 seconds
- For 10+ traders: increase to 120 seconds
- Built-in 1-second delay between trader requests

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| "Module not found" | Run `pip install -r requirements.txt` |
| No Telegram messages | Check bot token and chat_id, ensure bot is admin |
| API errors | Check internet connection, increase polling interval |
| High CPU usage | Increase `POLLING_INTERVAL` value |

---

## 📚 Documentation

- **Logs**: Check `tracker.log` for detailed activity
- **Database**: SQLite file `tracker_data.db` contains full history
- **Hyperliquid API**: [Official Docs](https://hyperliquid.gitbook.io/hyperliquid-docs/)

---

## 🔒 Security

⚠️ **Important:**
- Never commit `config.py` with real tokens
- Keep your bot token secret
- This app is read-only (cannot execute trades)

---

## 📞 Contact

**Vadim Dolghin** — Python Backend Developer

- GitHub: [@abzatzz](https://github.com/abzatzz)
- LinkedIn: [vadim-dolghin](https://linkedin.com/in/vadim-dolghin)
- Telegram: [@Abzatzz](https://t.me/Abzatzz)
- Email: vadim.dolghin.dev@gmail.com

Open for freelance projects and contract work.

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

**Version**: 1.0.0  
**Status**: Production Ready ✅