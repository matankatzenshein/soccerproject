import sqlite3
import os
import pandas as pd

base_dir = os.path.dirname(os.path.dirname(__file__))
db_path = os.path.join(base_dir, "data", "football.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

leagues = {
    39: "Premier League",
    140: "La Liga",
    135: "Serie A",
    78: "Bundesliga",
    61: "Ligue 1"
}

for league_id, league_name in leagues.items():
    cursor.execute("""
        INSERT OR IGNORE INTO Leagues (id, name) VALUES (?, ?)
    """, (league_id, league_name))

conn.commit()
print("Inserted leagues into Leagues table")

raw_dir = os.path.join(base_dir, "data", "raw")

for file_name in os.listdir(raw_dir):
    if file_name.endswith(".csv"):
        csv_path = os.path.join(raw_dir, file_name)
        df = pd.read_csv(csv_path)

        league_key = file_name.replace(".csv", "")
        league_id = [lid for lid, name in leagues.items() if league_key in name.lower().replace(" ", "_")]
        if not league_id:
            continue
        league_id = league_id[0]

        teams = set(df["home_team"].tolist() + df["away_team"].tolist())
        for team_name in teams:
            cursor.execute("""
                INSERT OR IGNORE INTO Teams (league_id, name) VALUES (?, ?)
            """, (league_id, team_name))

        print(f"Inserted {len(teams)} teams into Teams table for league_id={league_id}")

        for _, row in df.iterrows():
            cursor.execute("SELECT id FROM Teams WHERE name = ? AND league_id = ?", (row["home_team"], league_id))
            home_id = cursor.fetchone()
            cursor.execute("SELECT id FROM Teams WHERE name = ? AND league_id = ?", (row["away_team"], league_id))
            away_id = cursor.fetchone()

            if not home_id or not away_id:
                continue

            cursor.execute("""
                           INSERT INTO Matches (fixture_id, league_id, date, home_id, away_id, home_goals, away_goals,
                                                season)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(fixture_id) DO
                           UPDATE SET
                               league_id = excluded.league_id,
                               date = excluded.date,
                               home_id = excluded.home_id,
                               away_id = excluded.away_id,
                               home_goals = excluded.home_goals,
                               away_goals = excluded.away_goals,
                               season = excluded.season
                           """, (
                               row["fixture_id"],
                               league_id,
                               row["date"],
                               home_id[0],
                               away_id[0],
                               None if pd.isna(row["home_goals"]) else int(row["home_goals"]),
                               None if pd.isna(row["away_goals"]) else int(row["away_goals"]),
                               row["season"]
                           ))

conn.commit()
print("Inserted matches into Matches table")

conn.close()
