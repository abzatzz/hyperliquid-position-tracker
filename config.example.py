# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = ""  # Get from @BotFather
TELEGRAM_CHAT_ID = 0     # Group chat ID (e.g., -1001234567890)

# Hyperliquid API Configuration
HYPERLIQUID_API_URL = "https://api.hyperliquid.xyz/info"

# Polling interval in seconds
POLLING_INTERVAL = 60

# List of trader addresses to monitor
TRADER_ADDRESSES = [
    '0xc2a30212a8DdAc9e123944d6e29FADdCe994E5f2',  # Example trader
    '0x9eec98d048d06d9cd75318fffa3f3960e081daab',
    '0xb317d2bc2d3d2df5fa441b5bae0ab9d8b07283ae'
    # Add more addresses here:
    # "0x1234567890abcdef1234567890abcdef12345678",
    # "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd",
]

# Database path
DATABASE_PATH = "tracker_data.db"

# Notification settings
NOTIFY_NEW_POSITION = True
NOTIFY_CLOSED_POSITION = True
NOTIFY_POSITION_SIZE_CHANGE = True
NOTIFY_NEW_ORDER = False
NOTIFY_CANCELLED_ORDER = False

# Minimum position size change to notify (in %)
MIN_POSITION_CHANGE_PERCENT = 0.0

# Logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR