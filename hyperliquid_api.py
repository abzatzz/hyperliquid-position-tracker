import requests
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class HyperliquidAPI:
    def __init__(self, api_url: str):
        self.api_url = api_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json'
        })

    def _make_request(self, payload: Dict) -> Optional[Dict]:
        """Make POST request to Hyperliquid API"""
        try:
            response = self.session.post(self.api_url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None

    def get_clearinghouse_state(self, user_address: str) -> Optional[Dict]:
        """Get user's clearinghouse state (positions)"""
        payload = {
            "type": "clearinghouseState",
            "user": user_address
        }
        return self._make_request(payload)

    def get_open_orders(self, user_address: str) -> Optional[List[Dict]]:
        """Get user's open orders"""
        payload = {
            "type": "frontendOpenOrders",
            "user": user_address
        }
        return self._make_request(payload)

    def parse_positions(self, clearinghouse_data: Dict) -> List[Dict]:
        """Parse positions from clearinghouse state"""
        if not clearinghouse_data or 'assetPositions' not in clearinghouse_data:
            return []

        positions = []
        for asset_position in clearinghouse_data['assetPositions']:
            position = asset_position.get('position', {})

            # Skip if no position size
            szi = position.get('szi', '0')
            if float(szi) == 0:
                continue

            # Determine side (LONG if positive, SHORT if negative)
            size = float(szi)
            side = 'LONG' if size > 0 else 'SHORT'
            size_abs = str(abs(size))

            parsed_position = {
                'coin': position.get('coin', 'UNKNOWN'),
                'side': side,
                'size': size_abs,
                'entry_price': position.get('entryPx', '0'),
                'position_value': position.get('positionValue', '0'),
                'unrealized_pnl': position.get('unrealizedPnl', '0'),
                'leverage_type': position.get('leverage', {}).get('type', 'cross'),
                'leverage_value': str(position.get('leverage', {}).get('value', 1))
            }

            positions.append(parsed_position)

        return positions

    def parse_orders(self, orders_data: List[Dict]) -> List[Dict]:
        """Parse orders from API response"""
        if not orders_data:
            return []

        parsed_orders = []
        for order in orders_data:
            parsed_order = {
                'coin': order.get('coin', 'UNKNOWN'),
                'order_id': str(order.get('oid', '')),
                'side': 'BUY' if order.get('side') == 'B' else 'SELL',
                'order_type': order.get('orderType', 'Limit'),
                'size': order.get('sz', '0'),
                'limit_price': order.get('limitPx', '0'),
                'trigger_price': order.get('triggerPx', '0'),
                'is_trigger': order.get('isTrigger', False),
                'reduce_only': order.get('reduceOnly', False)
            }

            parsed_orders.append(parsed_order)

        return parsed_orders

    def get_trader_data(self, user_address: str) -> Dict:
        """Get all trader data (positions and orders)"""
        logger.info(f"Fetching data for trader: {user_address}")

        # Get positions
        clearinghouse_state = self.get_clearinghouse_state(user_address)
        positions = []
        if clearinghouse_state:
            positions = self.parse_positions(clearinghouse_state)
            logger.debug(f"Found {len(positions)} positions")

        # Get orders
        orders_data = self.get_open_orders(user_address)
        orders = []
        if orders_data:
            orders = self.parse_orders(orders_data)
            logger.debug(f"Found {len(orders)} orders")

        return {
            'positions': positions,
            'orders': orders
        }