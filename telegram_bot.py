import logging
import requests
from typing import Dict, List

logger = logging.getLogger(__name__)


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    def _send_message(self, message: str):
        """Send message to Telegram group"""
        try:
            url = f"{self.api_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': True
            }
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info("Notification sent successfully")
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send Telegram message: {e}")

    def _format_address(self, address: str) -> str:
        """Format address for display (0xABCD...XYZ)"""
        if len(address) > 10:
            return f"{address[:6]}...{address[-4:]}"
        return address

    def _format_number(self, value: str) -> str:
        """Format number with commas"""
        try:
            num = float(value)
            if abs(num) >= 1000:
                return f"{num:,.2f}"
            elif abs(num) >= 1:
                return f"{num:.4f}"
            else:
                return f"{num:.6f}"
        except (ValueError, TypeError):
            return value

    def _format_percent(self, value: float) -> str:
        """Format percentage"""
        if value >= 0:
            return f"+{value:.2f}%"
        return f"{value:.2f}%"

    def _format_portfolio(self, positions: List[Dict]) -> str:
        """Format current portfolio positions"""
        if not positions:
            return "💼 Позиций нет"

        lines = ["💼 Текущий портфель:", ""]

        for pos in positions:
            side_emoji = "🟢" if pos['side'] == 'LONG' else "🔴"
            lines.append(f"📊 {pos['coin']}")
            lines.append(f"   {side_emoji} {pos['side']}  {self._format_number(pos['size'])}")
            lines.append(f"   📍 ${self._format_number(pos['entry_price'])}")
            lines.append("")

        return "\n".join(lines).rstrip()

    def notify_new_position(self, trader_address: str, position: Dict, all_positions: List[Dict]):
        """Notify about new position opened"""
        side_emoji = "🟢" if position['side'] == 'LONG' else "🔴"

        message = f"""
    🔔 <b>ИЗМЕНЕНИЕ ПОРТФЕЛЯ</b>
    Трейдер: <code>{self._format_address(trader_address)}</code>
    ━━━━━━━━━━━━━━━━━━━

    📊 <b>НОВАЯ ПОЗИЦИЯ:</b>
    🆕 <b>{position['coin']}</b>
       {side_emoji} {position['side']}  <b>{self._format_number(position['size'])}</b>
       📍 <b>${self._format_number(position['entry_price'])}</b>

    ━━━━━━━━━━━━━━━━━━━
    {self._format_portfolio(all_positions)}

    🔗 <a href="https://hyperdash.info/trader/{trader_address}">Профиль</a>
    """
        self._send_message(message.strip())

    def notify_closed_position(self, trader_address: str, position: Dict, all_positions: List[Dict]):
        """Notify about position closed"""
        side_emoji = "🟢" if position['side'] == 'LONG' else "🔴"

        try:
            pnl = float(position.get('unrealized_pnl', '0'))
            pnl_emoji = "💚" if pnl >= 0 else "❤️"
            entry_value = float(position['entry_price']) * float(position['size'])
            pnl_percent = (pnl / entry_value * 100) if entry_value > 0 else 0
        except (ValueError, ZeroDivisionError):
            pnl = 0
            pnl_percent = 0
            pnl_emoji = "💚"

        message = f"""
    🔔 <b>ИЗМЕНЕНИЕ ПОРТФЕЛЯ</b>
    Трейдер: <code>{self._format_address(trader_address)}</code>
    ━━━━━━━━━━━━━━━━━━━

    📊 <b>ЗАКРЫТА:</b>
    ❌ <b>{position['coin']}</b> {side_emoji} {position['side']} <b>{self._format_number(position['size'])}</b>
       {pnl_emoji} PnL: <b>${self._format_number(str(pnl))} ({self._format_percent(pnl_percent)})</b>

    ━━━━━━━━━━━━━━━━━━━
    {self._format_portfolio(all_positions)}

    🔗 <a href="https://hyperdash.info/trader/{trader_address}">Профиль</a>
    """
        self._send_message(message.strip())

    def notify_position_changed(self, trader_address: str, old_position: Dict, new_position: Dict, all_positions: List[Dict]):
        """Notify about position size change"""
        try:
            old_size = float(old_position['size'])
            new_size = float(new_position['size'])
            change_percent = ((new_size - old_size) / old_size * 100) if old_size > 0 else 0
            change_emoji = "🔼" if new_size > old_size else "🔽"
        except (ValueError, ZeroDivisionError):
            old_size = 0
            new_size = 0
            change_percent = 0
            change_emoji = "🔄"

        try:
            old_entry = float(old_position['entry_price'])
            new_entry = float(new_position['entry_price'])
        except ValueError:
            old_entry = 0
            new_entry = 0

        message = f"""
    🔔 <b>ИЗМЕНЕНИЕ ПОРТФЕЛЯ</b>
    Трейдер: <code>{self._format_address(trader_address)}</code>
    ━━━━━━━━━━━━━━━━━━━

    📊 <b>ИЗМЕНЕНИЕ:</b>
    📈 <b>{new_position['coin']}</b>
       {change_emoji} Размер: <b>{self._format_number(str(old_size))} → {self._format_number(str(new_size))}</b> ({self._format_percent(change_percent)})
       📍 Ср. цена: <b>${self._format_number(str(old_entry))} → ${self._format_number(str(new_entry))}</b>

    ━━━━━━━━━━━━━━━━━━━
    {self._format_portfolio(all_positions)}

    🔗 <a href="https://hyperdash.info/trader/{trader_address}">Профиль</a>
    """
        self._send_message(message.strip())

    def notify_new_order(self, trader_address: str, order: Dict):
        """Notify about new order"""
        side_emoji = "🟢" if order['side'] == 'BUY' else "🔴"
        order_type = order['order_type']

        message = f"""
🎯 <b>НОВЫЙ ОРДЕР</b>
Трейдер: <code>{self._format_address(trader_address)}</code>
━━━━━━━━━━━━━━━━━━━
📊 Актив: <b>{order['coin']}</b>
📝 Тип: <b>{order_type}</b>
{side_emoji} Сторона: <b>{order['side']}</b>
💰 Размер: <b>{self._format_number(order['size'])}</b>
"""

        if order.get('limit_price') and float(order['limit_price']) > 0:
            message += f"🎯 Лимит: <b>${self._format_number(order['limit_price'])}</b>\n"

        if order.get('trigger_price') and float(order['trigger_price']) > 0:
            message += f"⚡️ Триггер: <b>${self._format_number(order['trigger_price'])}</b>\n"

        if order.get('reduce_only'):
            message += f"🔒 Reduce Only: <b>Да</b>\n"

        message += f"🔗 <a href=\"https://hyperdash.info/trader/{trader_address}\">Профиль</a>"

        self._send_message(message.strip())

    def notify_cancelled_order(self, trader_address: str, order: Dict):
        """Notify about cancelled order"""
        side_emoji = "🟢" if order['side'] == 'BUY' else "🔴"

        message = f"""
🚫 <b>ОРДЕР ОТМЕНЁН</b>
Трейдер: <code>{self._format_address(trader_address)}</code>
━━━━━━━━━━━━━━━━━━━
📊 Актив: <b>{order['coin']}</b>
📝 Тип: <b>{order['order_type']}</b>
{side_emoji} Сторона: <b>{order['side']}</b>
💰 Размер: <b>{self._format_number(order['size'])}</b>
🔗 <a href="https://hyperdash.info/trader/{trader_address}">Профиль</a>
"""
        self._send_message(message.strip())

    def notify_error(self, error_message: str):
        """Notify about error"""
        message = f"""
⚠️ <b>ОШИБКА</b>
━━━━━━━━━━━━━━━━━━━
{error_message}
"""
        self._send_message(message.strip())

    def test_connection(self) -> bool:
        """Test bot connection"""
        try:
            url = f"{self.api_url}/getMe"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get('ok'):
                logger.info("Bot connection successful")
                return True
            else:
                logger.error(f"Bot connection failed: {data}")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"Bot connection failed: {e}")
            return False
