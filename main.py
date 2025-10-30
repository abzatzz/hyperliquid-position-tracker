import logging
import sys
import time
import schedule
from storage import Storage
from hyperliquid_api import HyperliquidAPI
from telegram_bot import TelegramNotifier
from tracker import PositionTracker
import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('tracker.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)


def validate_config():
    """Validate configuration before starting"""
    errors = []

    if config.TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        errors.append("TELEGRAM_BOT_TOKEN not configured")

    if config.TELEGRAM_CHAT_ID == "YOUR_CHAT_ID_HERE":
        errors.append("TELEGRAM_CHAT_ID not configured")

    if not config.TRADER_ADDRESSES:
        errors.append("TRADER_ADDRESSES list is empty")

    if errors:
        logger.error("Configuration errors:")
        for error in errors:
            logger.error(f"  - {error}")
        return False

    return True


def initialize_components():
    """Initialize all components"""
    logger.info("Initializing components...")

    # Initialize storage
    storage = Storage(config.DATABASE_PATH)
    logger.info(f"Database initialized: {config.DATABASE_PATH}")

    # Initialize API client
    api = HyperliquidAPI(config.HYPERLIQUID_API_URL)
    logger.info(f"API client initialized: {config.HYPERLIQUID_API_URL}")

    # Initialize Telegram notifier
    notifier = TelegramNotifier(config.TELEGRAM_BOT_TOKEN, config.TELEGRAM_CHAT_ID)
    logger.info("Telegram notifier initialized")

    # Test Telegram connection
    if not notifier.test_connection():
        logger.error("Failed to connect to Telegram bot")
        sys.exit(1)

    logger.info("Telegram bot connection successful")

    # Initialize tracker
    tracker = PositionTracker(storage, api, notifier)
    logger.info("Position tracker initialized")

    return tracker, notifier


def run_tracking_cycle(tracker: PositionTracker):
    """Run one tracking cycle"""
    try:
        logger.info("=" * 50)
        logger.info("Starting new tracking cycle")
        logger.info("=" * 50)

        tracker.track_all_traders()

        logger.info("Tracking cycle completed successfully")

    except Exception as e:
        logger.error(f"Error in tracking cycle: {e}", exc_info=True)


def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Hyperliquid Position Tracker Starting")
    logger.info("=" * 60)

    # Validate configuration
    if not validate_config():
        logger.error("Configuration validation failed. Please check config.py")
        sys.exit(1)

    logger.info("Configuration validated successfully")
    logger.info(f"Tracking {len(config.TRADER_ADDRESSES)} trader(s)")
    logger.info(f"Polling interval: {config.POLLING_INTERVAL} seconds")

    # Initialize components
    tracker, notifier = initialize_components()

    # Send startup notification
    startup_message = f"""
                        🚀 <b>Трекер запущен</b>
                        ━━━━━━━━━━━━━━━━━━━
                        📊 Отслеживаем: <b>{len(config.TRADER_ADDRESSES)}</b> трейдер(ов)
                        ⏱ Интервал: <b>{config.POLLING_INTERVAL} сек</b>
                        ✅ Готов к работе
                        """
    notifier._send_message(startup_message.strip())

    # Run first cycle immediately
    logger.info("Running initial tracking cycle...")
    run_tracking_cycle(tracker)

    # Schedule periodic tracking
    schedule.every(config.POLLING_INTERVAL).seconds.do(run_tracking_cycle, tracker)

    logger.info(f"Scheduler configured: every {config.POLLING_INTERVAL} seconds")
    logger.info("Tracker is running. Press Ctrl+C to stop.")

    # Main loop
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
        shutdown_message = """
                            🛑 <b>Трекер остановлен</b>
                            ━━━━━━━━━━━━━━━━━━━
                            Работа завершена
                            """
        notifier._send_message(shutdown_message.strip())
        logger.info("Tracker stopped gracefully")
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        error_message = f"""
                        ⚠️ <b>Критическая ошибка</b>
                        ━━━━━━━━━━━━━━━━━━━
                        {str(e)}
                        Трекер остановлен
                        """
        notifier._send_message(error_message.strip())
        sys.exit(1)


if __name__ == "__main__":
    main()