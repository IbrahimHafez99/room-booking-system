"""
JSON database provider for storing and retrieving data.
Thread-safe implementation with file locking.
"""
import json
import os
from threading import Lock
from typing import Any, Dict, List, Optional
from ..config import settings


class JSONDatabase:
    """Thread-safe JSON database implementation."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize the database."""
        self.db_path = db_path or settings.DATABASE_PATH
        self._lock = Lock()
        self._ensure_database_exists()

    def _ensure_database_exists(self):
        """Ensure the database file and directory exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        if not os.path.exists(self.db_path):
            initial_data = {
                "users": [],
                "rooms": [],
                "bookings": [],
            }
            with open(self.db_path, "w") as f:
                json.dump(initial_data, f, indent=2)

    def _read_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Read data from the JSON file."""
        try:
            with open(self.db_path, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            # Return empty structure if file is corrupted or missing
            return {"users": [], "rooms": [], "bookings": []}

    def _write_data(self, data: Dict[str, List[Dict[str, Any]]]):
        """Write data to the JSON file."""
        with open(self.db_path, "w") as f:
            json.dump(data, f, indent=2)

    def get_collection(self, collection_name: str) -> List[Dict[str, Any]]:
        """Get all records from a collection."""
        with self._lock:
            data = self._read_data()
            return data.get(collection_name, [])

    def find_one(
        self, collection_name: str, query: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Find a single record matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            for record in collection:
                if all(record.get(key) == value for key, value in query.items()):
                    return record
            return None

    def find_many(
        self, collection_name: str, query: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Find all records matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            if query is None:
                return collection

            results = []
            for record in collection:
                if all(record.get(key) == value for key, value in query.items()):
                    results.append(record)
            return results

    def insert_one(
        self, collection_name: str, record: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Insert a single record into the collection."""
        with self._lock:
            data = self._read_data()

            if collection_name not in data:
                data[collection_name] = []

            data[collection_name].append(record)
            self._write_data(data)
            return record

    def update_one(
        self,
        collection_name: str,
        query: Dict[str, Any],
        update: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """Update a single record matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            for i, record in enumerate(collection):
                if all(record.get(key) == value for key, value in query.items()):
                    collection[i].update(update)
                    self._write_data(data)
                    return collection[i]
            return None

    def delete_one(
        self, collection_name: str, query: Dict[str, Any]
    ) -> bool:
        """Delete a single record matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            for i, record in enumerate(collection):
                if all(record.get(key) == value for key, value in query.items()):
                    del collection[i]
                    self._write_data(data)
                    return True
            return False

    def delete_many(
        self, collection_name: str, query: Dict[str, Any]
    ) -> int:
        """Delete all records matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            initial_count = len(collection)
            data[collection_name] = [
                record
                for record in collection
                if not all(record.get(key) == value for key, value in query.items())
            ]

            deleted_count = initial_count - len(data[collection_name])
            if deleted_count > 0:
                self._write_data(data)
            return deleted_count

    def count(
        self, collection_name: str, query: Optional[Dict[str, Any]] = None
    ) -> int:
        """Count records matching the query."""
        with self._lock:
            data = self._read_data()
            collection = data.get(collection_name, [])

            if query is None:
                return len(collection)

            count = 0
            for record in collection:
                if all(record.get(key) == value for key, value in query.items()):
                    count += 1
            return count


# Create a global database instance
db = JSONDatabase()
