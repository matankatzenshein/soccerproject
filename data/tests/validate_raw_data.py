import os
import pandas as pd
import sqlite3

# Define base directory and raw data folder
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
raw_dir = os.path.join(base_dir, "data", "raw")

print("***** Running QA checks on raw CSV files *****")

for file_name in os.listdir(raw_dir):
    if not file_name.endswith(".csv"):
        continue

    csv_path = os.path.join(raw_dir, file_name)
    df = pd.read_csv(csv_path)

    print(f"\nChecking {file_name}:")

    # 1. Check that the file is not empty
    if df.empty:
        print("File is empty")
        continue

    # 2. Check that all required columns exist
    expected_cols = {"fixture_id", "date", "home_team", "away_team", "home_goals", "away_goals", "season"}
    missing_cols = expected_cols - set(df.columns)
    if missing_cols:
        print(f"Missing columns: {missing_cols}")

    # 3. Check that there are no fully empty rows
    empty_rows = df[df.isnull().all(axis=1)]
    if not empty_rows.empty:
        print(f"Found {len(empty_rows)} fully empty rows")

    # 4. Check that no match has the same team as home and away
    same_teams = df[df["home_team"] == df["away_team"]]
    if not same_teams.empty:
        print(f"Found {len(same_teams)} matches with home=away")

    # 5. Check that fixture_id values are unique
    duplicates = df[df.duplicated(subset=["fixture_id"], keep=False)]
    if not duplicates.empty:
        print(f"Found {len(duplicates)} duplicate fixture_id values")

    print("CSV validation completed\n")

print("***** Running QA checks on SQLite db *****\n")

db_path = os.path.join(base_dir, "data", "football.db")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 1. Tables exist
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [t[0] for t in cursor.fetchall()]
print("Tables found:", tables)

# 2. No duplicate fixture_id in Matches
cursor.execute("""SELECT fixture_id, COUNT(*) FROM Matches GROUP BY fixture_id HAVING COUNT(*) > 1;""")
duplicates = cursor.fetchall()

if duplicates:
    print("Duplicate fixture_id in Matches:")
    for dup in duplicates:
        print(f"   fixture_id={dup[0]}, count={dup[1]}")
else:
    print("No duplicate fixture_id in Matches")

# 3. No match where home=away
cursor.execute("SELECT fixture_id, home_id, away_id FROM Matches WHERE home_id = away_id;")
same_team_matches = cursor.fetchall()

if same_team_matches:
    print("Matches with home=away:")
    for match in same_team_matches:
        print(f"   fixture_id={match[0]}, team_id={match[1]}")
else:
    print("No matches with home=away")


# 4. Teams always linked to valid league
cursor.execute("SELECT id, name, league_id FROM Teams WHERE league_id NOT IN (SELECT id FROM Leagues);")
bad_teams = cursor.fetchall()
if bad_teams:
    print("Teams with invalid league_id:")
    for team in bad_teams:
        print(f"   id={team[0]}, name={team[1]}, league_id={team[2]}")
else:
    print("All teams linked to valid leagues")


# 5. Matches always linked to valid league
cursor.execute("""
    SELECT m.fixture_id, m.league_id, t1.league_id, t2.league_id
    FROM Matches m
    JOIN Teams t1 ON m.home_id = t1.id
    JOIN Teams t2 ON m.away_id = t2.id
    WHERE (m.league_id != t1.league_id OR m.league_id != t2.league_id);
""")
bad_links = cursor.fetchall()

if bad_links:
    print("Matches with league mismatch:")
    for row in bad_links:
        print(f"   fixture_id={row[0]}, match_league={row[1]}, home_league={row[2]}, away_league={row[3]}")
else:
    print("All matches correctly linked to leagues")



# 6. Season column not null in Matches
cursor.execute("SELECT fixture_id, season FROM Matches WHERE season IS NULL OR season = '';")
no_season_matches = cursor.fetchall()

if no_season_matches:
    print("Matches without season:")
    for match in no_season_matches:
        print(f"   fixture_id={match[0]}, season='{match[1]}'")
else:
    print("All matches have season")

# 7: Past matches should always have goals filled
cursor.execute("""
    SELECT fixture_id, date, home_goals, away_goals
    FROM Matches
    WHERE date < DATE('now')
      AND (home_goals IS NULL OR away_goals IS NULL);
""")
past_missing = cursor.fetchall()

if past_missing:
    print("Past matches missing goals:")
    for row in past_missing:
        print(f"   fixture_id={row[0]}, date={row[1]}, goals=({row[2]}, {row[3]})")
else:
    print("All past matches have goals")

# 8: Future matches should always have NULL goals
cursor.execute("""
    SELECT fixture_id, date, home_goals, away_goals
    FROM Matches
    WHERE date >= DATE('now')
      AND (home_goals IS NOT NULL OR away_goals IS NOT NULL);
""")
future_with_goals = cursor.fetchall()

if future_with_goals:
    print("Future matches already have goals filled:")
    for row in future_with_goals:
        print(f"   fixture_id={row[0]}, date={row[1]}, goals=({row[2]}, {row[3]})")
else:
    print("Future matches correctly have NULL goals")

conn.close()
