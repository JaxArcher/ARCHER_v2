"""
Tier 3: Semantic Memory
Stores facts, user profile, and preferences in SQLite.
"""

import json
import logging
from typing import Dict, Any, List, Optional
from src.core.database import get_database

class SemanticMemory:
    """
    Manages semantic memory (facts, profile).
    """
    
    def __init__(self):
        self.logger = logging.getLogger("SemanticMemory")
        self.db = get_database()

    def add_fact(self, category: str, key: str, value: Any, user_id: str = "default"):
        """
        Add or update a semantic fact.
        """
        try:
            val_str = json.dumps(value) if not isinstance(value, str) else value
            
            self.db.execute(
                """
                INSERT INTO semantic_memory (category, key, value, user_id)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(key, user_id) DO UPDATE SET
                    value = excluded.value,
                    last_updated = CURRENT_TIMESTAMP
                """,
                (category, key, val_str, user_id)
            )
            self.logger.debug(f"Stored fact: {category}.{key} = {value}")
        except Exception as e:
            self.logger.error(f"Failed to add fact: {e}")

    def get_fact(self, key: str, user_id: str = "default") -> Optional[Any]:
        """
        Retrieve a specific fact.
        """
        try:
            row = self.db.fetchone(
                "SELECT value FROM semantic_memory WHERE key = ? AND user_id = ?",
                (key, user_id)
            )
            if row:
                try:
                    return json.loads(row['value'])
                except:
                    return row['value']
            return None
        except Exception as e:
            self.logger.error(f"Error retrieving fact: {e}")
            return None

    def get_category(self, category: str, user_id: str = "default") -> Dict[str, Any]:
        """
        Get all facts in a category.
        """
        try:
            rows = self.db.fetchall(
                "SELECT key, value FROM semantic_memory WHERE category = ? AND user_id = ?",
                (category, user_id)
            )
            result = {}
            for row in rows:
                k = row['key']
                v = row['value']
                try:
                    v = json.loads(v)
                except:
                    pass
                result[k] = v
            return result
        except Exception as e:
            self.logger.error(f"Error retrieving category: {e}")
            return {}
