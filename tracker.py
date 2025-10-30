import logging
import time
from typing import Dict, List
from storage import Storage
from hyperliquid_api import HyperliquidAPI
from telegram_bot import TelegramNotifier
import config

logger = logging.getLogger(__name__)


class PositionTracker:
    def __init__(self, storage: Storage, api: HyperliquidAPI, notifier: TelegramNotifier):
        self.storage = storage
        self.api = api
        self.notifier = notifier

    def _get_position_key(self, position: Dict) -> str:
        """Generate unique key for position"""
        return f"{position['coin']}_{position['side']}"

    def _get_order_key(self, order: Dict) -> str:
        """Generate unique key for order"""
        return order['order_id']

    def _should_notify_position_change(self, old_size: float, new_size: float) -> bool:
        """Check if position size change is significant enough to notify"""
        if old_size == 0:
            return True

            # If threshold is 0, notify on ANY change
        if config.MIN_POSITION_CHANGE_PERCENT == 0.0:
            return old_size != new_size

        change_percent = abs((new_size - old_size) / old_size * 100)
        return change_percent >= config.MIN_POSITION_CHANGE_PERCENT

    def process_positions(self, trader_address: str, current_positions: List[Dict]):
        """Process positions and detect changes"""
        timestamp = int(time.time() * 1000)

        # Get stored positions
        stored_positions = self.storage.get_active_positions(trader_address)
        stored_dict = {self._get_position_key(p): p for p in stored_positions}

        # Current positions map
        current_dict = {self._get_position_key(p): p for p in current_positions}

        # Detect new positions
        for key, position in current_dict.items():
            if key not in stored_dict:
                # New position opened
                logger.info(f"New position detected: {trader_address} - {position['coin']} {position['side']}")

                if config.NOTIFY_NEW_POSITION:
                    # Get all current positions for portfolio display
                    all_current = list(current_dict.values())
                    self.notifier.notify_new_position(trader_address, position, all_current)

                self.storage.save_position(trader_address, position, timestamp)
                self.storage.save_change_history(
                    trader_address,
                    'NEW_POSITION',
                    position
                )
            else:
                # Position exists, check for size changes
                old_position = stored_dict[key]
                old_size = float(old_position['size'])
                new_size = float(position['size'])

                if old_size != new_size and self._should_notify_position_change(old_size, new_size):
                    logger.info(f"Position changed: {trader_address} - {position['coin']} {old_size} -> {new_size}")

                    if config.NOTIFY_POSITION_SIZE_CHANGE:
                        # Get all current positions for portfolio display
                        all_current = list(current_dict.values())
                        self.notifier.notify_position_changed(trader_address, old_position, position, all_current)

                    self.storage.save_position(trader_address, position, timestamp)
                    self.storage.save_change_history(
                        trader_address,
                        'POSITION_SIZE_CHANGED',
                        {
                            'coin': position['coin'],
                            'side': position['side'],
                            'old_size': str(old_size),
                            'new_size': str(new_size),
                            'old_entry': old_position['entry_price'],
                            'new_entry': position['entry_price']
                        }
                    )
                else:
                    # Update position data (price changes, pnl, etc.)
                    self.storage.save_position(trader_address, position, timestamp)

        # Detect closed positions
        for key, old_position in stored_dict.items():
            if key not in current_dict:
                # Position closed
                logger.info(f"Position closed: {trader_address} - {old_position['coin']} {old_position['side']}")

                if config.NOTIFY_CLOSED_POSITION:
                    # Get remaining positions after this one closed
                    all_current = list(current_dict.values())
                    self.notifier.notify_closed_position(trader_address, old_position, all_current)

                self.storage.close_position(
                    trader_address,
                    old_position['coin'],
                    old_position['side'],
                    timestamp
                )
                self.storage.save_change_history(
                    trader_address,
                    'POSITION_CLOSED',
                    old_position
                )

    def process_orders(self, trader_address: str, current_orders: List[Dict]):
        """Process orders and detect changes"""
        timestamp = int(time.time() * 1000)

        # Get stored orders
        stored_orders = self.storage.get_active_orders(trader_address)
        stored_dict = {self._get_order_key(o): o for o in stored_orders}

        # Current orders map
        current_dict = {self._get_order_key(o): o for o in current_orders}

        # Detect new orders
        for key, order in current_dict.items():
            if key not in stored_dict:
                # New order placed
                logger.info(f"New order detected: {trader_address} - {order['coin']} {order['side']}")

                if config.NOTIFY_NEW_ORDER:
                    self.notifier.notify_new_order(trader_address, order)

                self.storage.save_order(trader_address, order, timestamp)
                self.storage.save_change_history(
                    trader_address,
                    'NEW_ORDER',
                    order
                )
            else:
                # Order exists, just update it
                self.storage.save_order(trader_address, order, timestamp)

        # Detect cancelled/filled orders
        for key, old_order in stored_dict.items():
            if key not in current_dict:
                # Order cancelled or filled
                logger.info(f"Order removed: {trader_address} - {old_order['coin']} {old_order['side']}")

                if config.NOTIFY_CANCELLED_ORDER:
                    self.notifier.notify_cancelled_order(trader_address, old_order)

                self.storage.close_order(trader_address, old_order['order_id'], timestamp)
                self.storage.save_change_history(
                    trader_address,
                    'ORDER_CANCELLED',
                    old_order
                )

    def track_trader(self, trader_address: str):
        """Track single trader - get data and process changes"""
        try:
            logger.info(f"Tracking trader: {trader_address}")

            # Get current data from API
            trader_data = self.api.get_trader_data(trader_address)

            # Process positions
            self.process_positions(trader_address, trader_data['positions'])

            # Process orders
            self.process_orders(trader_address, trader_data['orders'])

            logger.info(f"Successfully tracked trader: {trader_address}")

        except Exception as e:
            logger.error(f"Error tracking trader {trader_address}: {e}")
            self.notifier.notify_error(f"Ошибка при отслеживании {trader_address[:10]}...: {str(e)}")

    def track_all_traders(self):
        """Track all configured traders"""
        logger.info(f"Starting tracking cycle for {len(config.TRADER_ADDRESSES)} traders")

        for trader_address in config.TRADER_ADDRESSES:
            self.track_trader(trader_address)
            # Small delay between traders to avoid rate limiting
            time.sleep(1)

        logger.info("Tracking cycle completed")
