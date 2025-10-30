import sqlite3
import json
from typing import List, Dict, Optional
from datetime import datetime


class Storage:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Table for positions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trader_address TEXT NOT NULL,
                coin TEXT NOT NULL,
                side TEXT NOT NULL,
                size TEXT NOT NULL,
                entry_price TEXT NOT NULL,
                position_value TEXT NOT NULL,
                unrealized_pnl TEXT,
                leverage_type TEXT,
                leverage_value TEXT,
                timestamp INTEGER NOT NULL,
                is_active INTEGER DEFAULT 1,
                UNIQUE(trader_address, coin, side)
            )
        """)

        # Table for orders
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trader_address TEXT NOT NULL,
                coin TEXT NOT NULL,
                order_id TEXT NOT NULL,
                side TEXT NOT NULL,
                order_type TEXT NOT NULL,
                size TEXT NOT NULL,
                limit_price TEXT,
                trigger_price TEXT,
                timestamp INTEGER NOT NULL,
                is_active INTEGER DEFAULT 1,
                UNIQUE(trader_address, order_id)
            )
        """)

        # Table for changes history
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS change_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trader_address TEXT NOT NULL,
                change_type TEXT NOT NULL,
                change_data TEXT NOT NULL,
                timestamp INTEGER NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    def get_active_positions(self, trader_address: str) -> List[Dict]:
        """Get all active positions for a trader"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM positions 
            WHERE trader_address = ? AND is_active = 1
        """, (trader_address,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_active_orders(self, trader_address: str) -> List[Dict]:
        """Get all active orders for a trader"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM orders 
            WHERE trader_address = ? AND is_active = 1
        """, (trader_address,))

        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def save_position(self, trader_address: str, position: Dict, timestamp: int):
        """Save or update a position"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO positions (
                trader_address, coin, side, size, entry_price, 
                position_value, unrealized_pnl, leverage_type, 
                leverage_value, timestamp, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            trader_address,
            position['coin'],
            position['side'],
            position['size'],
            position['entry_price'],
            position['position_value'],
            position.get('unrealized_pnl', '0'),
            position.get('leverage_type', ''),
            position.get('leverage_value', ''),
            timestamp
        ))

        conn.commit()
        conn.close()

    def close_position(self, trader_address: str, coin: str, side: str, timestamp: int):
        """Mark position as closed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE positions 
            SET is_active = 0, timestamp = ?
            WHERE trader_address = ? AND coin = ? AND side = ? AND is_active = 1
        """, (timestamp, trader_address, coin, side))

        conn.commit()
        conn.close()

    def save_order(self, trader_address: str, order: Dict, timestamp: int):
        """Save or update an order"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO orders (
                trader_address, coin, order_id, side, order_type,
                size, limit_price, trigger_price, timestamp, is_active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            trader_address,
            order['coin'],
            order['order_id'],
            order['side'],
            order['order_type'],
            order['size'],
            order.get('limit_price', ''),
            order.get('trigger_price', ''),
            timestamp
        ))

        conn.commit()
        conn.close()

    def close_order(self, trader_address: str, order_id: str, timestamp: int):
        """Mark order as closed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE orders 
            SET is_active = 0, timestamp = ?
            WHERE trader_address = ? AND order_id = ? AND is_active = 1
        """, (timestamp, trader_address, order_id))

        conn.commit()
        conn.close()

    def save_change_history(self, trader_address: str, change_type: str, change_data: Dict):
        """Save change event to history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        timestamp = int(datetime.now().timestamp() * 1000)

        cursor.execute("""
            INSERT INTO change_history (trader_address, change_type, change_data, timestamp)
            VALUES (?, ?, ?, ?)
        """, (trader_address, change_type, json.dumps(change_data), timestamp))

        conn.commit()
        conn.close()