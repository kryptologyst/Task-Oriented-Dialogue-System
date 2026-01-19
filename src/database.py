"""
Database layer for storing and managing flight bookings.
"""

import sqlite3
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class BookingDatabase:
    """Database manager for flight bookings."""
    
    def __init__(self, db_path: str = "data/bookings.db"):
        """
        Initialize the database.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self) -> None:
        """Ensure database directory exists."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self) -> None:
        """Initialize database tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create bookings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    booking_id TEXT UNIQUE NOT NULL,
                    user_id TEXT,
                    from_city TEXT NOT NULL,
                    to_city TEXT NOT NULL,
                    travel_date TEXT NOT NULL,
                    passengers INTEGER NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT
                )
            """)
            
            # Create dialogue_sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS dialogue_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    user_id TEXT,
                    dialogue_state TEXT,
                    turn_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
    
    def create_booking(self, booking_data: Dict[str, Any]) -> str:
        """
        Create a new booking.
        
        Args:
            booking_data: Booking information
            
        Returns:
            Booking ID
        """
        booking_id = f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO bookings 
                (booking_id, user_id, from_city, to_city, travel_date, passengers, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                booking_id,
                booking_data.get('user_id', 'anonymous'),
                booking_data['from'],
                booking_data['to'],
                booking_data['date'],
                booking_data.get('passengers', 1),
                json.dumps(booking_data.get('metadata', {}))
            ))
            
            conn.commit()
        
        logger.info(f"Created booking {booking_id}")
        return booking_id
    
    def get_booking(self, booking_id: str) -> Optional[Dict[str, Any]]:
        """
        Get booking by ID.
        
        Args:
            booking_id: Booking ID
            
        Returns:
            Booking data or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM bookings WHERE booking_id = ?
            """, (booking_id,))
            
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                booking = dict(zip(columns, row))
                booking['metadata'] = json.loads(booking['metadata'] or '{}')
                return booking
        
        return None
    
    def update_booking(self, booking_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update booking information.
        
        Args:
            booking_id: Booking ID
            updates: Fields to update
            
        Returns:
            True if updated successfully
        """
        if not updates:
            return False
        
        # Build dynamic update query
        set_clauses = []
        values = []
        
        for key, value in updates.items():
            if key == 'metadata':
                value = json.dumps(value)
            set_clauses.append(f"{key} = ?")
            values.append(value)
        
        set_clauses.append("updated_at = CURRENT_TIMESTAMP")
        values.append(booking_id)
        
        query = f"UPDATE bookings SET {', '.join(set_clauses)} WHERE booking_id = ?"
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(query, values)
            conn.commit()
            
            return cursor.rowcount > 0
    
    def cancel_booking(self, booking_id: str) -> bool:
        """
        Cancel a booking.
        
        Args:
            booking_id: Booking ID
            
        Returns:
            True if cancelled successfully
        """
        return self.update_booking(booking_id, {'status': 'cancelled'})
    
    def get_user_bookings(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all bookings for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of booking data
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM bookings WHERE user_id = ? ORDER BY created_at DESC
            """, (user_id,))
            
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            bookings = []
            for row in rows:
                booking = dict(zip(columns, row))
                booking['metadata'] = json.loads(booking['metadata'] or '{}')
                bookings.append(booking)
            
            return bookings
    
    def save_dialogue_session(self, session_id: str, user_id: str, 
                            dialogue_state: Dict[str, Any]) -> None:
        """
        Save dialogue session state.
        
        Args:
            session_id: Session ID
            user_id: User ID
            dialogue_state: Current dialogue state
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Check if session exists
            cursor.execute("SELECT id FROM dialogue_sessions WHERE session_id = ?", (session_id,))
            exists = cursor.fetchone() is not None
            
            if exists:
                # Update existing session
                cursor.execute("""
                    UPDATE dialogue_sessions 
                    SET dialogue_state = ?, turn_count = ?, last_activity = CURRENT_TIMESTAMP
                    WHERE session_id = ?
                """, (json.dumps(dialogue_state), dialogue_state.get('turn_count', 0), session_id))
            else:
                # Create new session
                cursor.execute("""
                    INSERT INTO dialogue_sessions 
                    (session_id, user_id, dialogue_state, turn_count)
                    VALUES (?, ?, ?, ?)
                """, (session_id, user_id, json.dumps(dialogue_state), dialogue_state.get('turn_count', 0)))
            
            conn.commit()
    
    def get_dialogue_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get dialogue session state.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM dialogue_sessions WHERE session_id = ?
            """, (session_id,))
            
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                session = dict(zip(columns, row))
                session['dialogue_state'] = json.loads(session['dialogue_state'] or '{}')
                return session
        
        return None
    
    def cleanup_old_sessions(self, days: int = 7) -> int:
        """
        Clean up old dialogue sessions.
        
        Args:
            days: Number of days to keep sessions
            
        Returns:
            Number of sessions deleted
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                DELETE FROM dialogue_sessions 
                WHERE last_activity < datetime('now', '-{} days')
            """.format(days))
            
            deleted_count = cursor.rowcount
            conn.commit()
            
            return deleted_count
