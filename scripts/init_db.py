import sqlite3
import os

base_dir = os.path.dirname(os.path.dirname(__file__))
db_path = os.path.join(base_dir, "data", "football.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Leagues (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Teams (
    id INTEGER PRIMARY KEY,
    league_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    FOREIGN KEY (league_id) REFERENCES Leagues(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Matches (
    fixture_id INTEGER PRIMARY KEY,
    league_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    home_id INTEGER NOT NULL,
    away_id INTEGER NOT NULL,
    home_goals INTEGER,
    away_goals INTEGER,
    season TEXT NOT NULL,
    FOREIGN KEY (league_id) REFERENCES Leagues(id),
    FOREIGN KEY (home_id) REFERENCES Teams(id),
    FOREIGN KEY (away_id) REFERENCES Teams(id)
);
""")

print(f"Database initialized at: {db_path} with tables Leagues, Teams and Matches")

conn.commit()
conn.close()
