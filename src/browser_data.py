# Nutter - A Lightweight web browser based on WebKit2GTK
# Copyright (C) 2026 Ebrahim-git
# https://github.com/Ebrahim-git
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see:
# https://www.gnu.org/licenses/old-licenses/gpl-2.0.html



import sqlite3
from pathlib import Path
import time


class BrowserData:

    def __init__(self: BrowserData, database_path: str) -> None:

        Path(database_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.db = sqlite3.connect(database_path)

        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA busy_timeout=5000")

        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT,
                visited_at INTEGER NOT NULL
            );

            CREATE INDEX IF NOT EXISTS history_date
            ON history(visited_at DESC);

            CREATE TABLE IF NOT EXISTS bookmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL UNIQUE,
                title TEXT,
                folder TEXT DEFAULT 'Bookmarks'
            );

            CREATE TABLE IF NOT EXISTS tabs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position INTEGER NOT NULL,
                url TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT
            );
        """)

        self.db.commit()

    # HISTORY

    def add_history(self: BrowserData, url: str, title: str|None = None) -> None:

        self.db.execute(
            """
            INSERT INTO history (url, title, visited_at)
            VALUES (?, ?, ?)
            """,
            (url, title, int(time.time()))
        )

        self.db.commit()

    def get_history(self: BrowserData, limit: int =100) -> List[any]:

        return self.db.execute(
            """
            SELECT url, title, visited_at
            FROM history
            ORDER BY visited_at DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    def clear_history(self: BrowserData) -> None:

        self.db.execute("DELETE FROM history")
        self.db.commit()

    # BOOKMARKS

    def add_bookmark(self: BrowserData, url: str, title: str|None = None) -> None:

        self.db.execute(
            """
            INSERT INTO bookmarks (url, title)
            VALUES (?, ?)
            ON CONFLICT(url) DO UPDATE SET title=excluded.title
            """,
            (url, title)
        )

        self.db.commit()

    def get_bookmarks(self: BrowserData) -> List[any]:

        return self.db.execute(
            "SELECT id, url, title, folder FROM bookmarks"
        ).fetchall()

    def remove_bookmark(self: BrowserData, bookmark_id) -> None:

        self.db.execute(
            "DELETE FROM bookmarks WHERE id=?",
            (bookmark_id,)
        )

        self.db.commit()

    # PREFERENCES

    def set_preference(self: BrowserData, key: str, value: str) -> None:

        self.db.execute(
            """
            INSERT INTO preferences (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            """,
            (key, str(value))
        )

        self.db.commit()

    def get_preference(self: BrowserData, key: str, default: str|None = None) -> str|None:

        result = self.db.execute(
            "SELECT value FROM preferences WHERE key=?",
            (key,)
        ).fetchone()

        return result[0] if result else default

    # CLEANUP

    def close(self: BrowserData) -> None:
        self.db.close()
