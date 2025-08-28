import sqlite3
import logging
from datetime import datetime
from config import DATABASE_PATH

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create providers table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS providers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        website TEXT,
                        instagram TEXT,
                        twitter TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create offers table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS offers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        provider_id INTEGER,
                        source_type TEXT NOT NULL, -- website, twitter, instagram
                        source_url TEXT,
                        offer_provider TEXT,
                        coupon_code TEXT,
                        offer_type TEXT,
                        offer_value TEXT,
                        screenshot_path TEXT,
                        raw_text TEXT,
                        detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (provider_id) REFERENCES providers (id)
                    )
                ''')
                
                # Create screenshots table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS screenshots (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        offer_id INTEGER,
                        file_path TEXT NOT NULL,
                        taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (offer_id) REFERENCES offers (id)
                    )
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
    
    def add_provider(self, name, website, instagram, twitter):
        """Add a new provider to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO providers (name, website, instagram, twitter)
                    VALUES (?, ?, ?, ?)
                ''', (name, website, instagram, twitter))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Error adding provider {name}: {e}")
            return None
    
    def add_offer(self, provider_id, source_type, source_url, offer_data, screenshot_path=None, raw_text=None):
        """Add a new offer to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO offers (provider_id, source_type, source_url, offer_provider, 
                                      coupon_code, offer_type, offer_value, screenshot_path, raw_text)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (provider_id, source_type, source_url, offer_data.get('provider'),
                     offer_data.get('coupon_code'), offer_data.get('type'),
                     offer_data.get('value'), screenshot_path, raw_text))
                
                offer_id = cursor.lastrowid
                
                if screenshot_path:
                    cursor.execute('''
                        INSERT INTO screenshots (offer_id, file_path)
                        VALUES (?, ?)
                    ''', (offer_id, screenshot_path))
                
                conn.commit()
                return offer_id
        except Exception as e:
            logger.error(f"Error adding offer: {e}")
            return None
    
    def get_provider_id(self, name):
        """Get provider ID by name"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT id FROM providers WHERE name = ?', (name,))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting provider ID for {name}: {e}")
            return None
    
    def offer_exists(self, provider_id, source_type, source_url, offer_text):
        """Check if offer already exists to avoid duplicates"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id FROM offers 
                    WHERE provider_id = ? AND source_type = ? AND source_url = ?
                    AND raw_text LIKE ?
                ''', (provider_id, source_type, source_url, f"%{offer_text[:50]}%"))
                return cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"Error checking offer existence: {e}")
            return False
    
    def get_all_offers(self):
        """Get all offers with provider information"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT o.*, p.name as provider_name 
                    FROM offers o 
                    JOIN providers p ON o.provider_id = p.id 
                    ORDER BY o.detected_at DESC
                ''')
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error getting offers: {e}")
            return []
