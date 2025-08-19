"""
Script to fetch football fixtures from the top 5 European leagues
using the API-Football via RapidAPI. Saves data as CSV files in
project's data/raw directory.
"""

import requests
import os
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv("API_KEY")

# API endpoint and headers
url = "https://api-football-v1.p.rapidapi.com/v3/fixtures"
headers = {
    "x-rapidapi-key": API_KEY,
    "x-rapidapi-host": "api-football-v1.p.rapidapi.com"
}

# Top 5 European leagues with their IDs
leagues = {
    "premier_league": 39,
    "la_liga": 140,
    "serie_a": 135,
    "bundesliga": 78,
    "ligue_1": 61
}

# Determine last full season
current_year = datetime.now().year
if datetime.now().month < 7:
    last_full_season = current_year - 1
else:
    last_full_season = current_year

# Collect 5 past seasons + ongoing season if relevant
full_seasons = list(range(last_full_season - 5, last_full_season + 1))
seasons = full_seasons.copy()
if last_full_season != current_year:
    seasons.append(current_year)

print("Fetching seasons:", seasons)

# Ensure output directory (relative to project root)
base_dir = os.path.dirname(os.path.dirname(__file__))  # project root
output_dir = os.path.join(base_dir, "data", "raw")
os.makedirs(output_dir, exist_ok=True)

# Fetch fixtures for all leagues and seasons
for league_name, league_id in leagues.items():
    all_matches = []

    for season in seasons:
        print(f"Fetching {league_name}, season {season}/{season+1}...")

        querystring = {"league": str(league_id), "season": str(season)}
        response = requests.get(url, headers=headers, params=querystring)

        if response.status_code != 200:
            print(f" Error fetching {league_name} {season}: {response.status_code}")
            continue

        data = response.json()

        # Extract matches into a list of dicts
        for match in data["response"]:
            match_info = {
                "fixture_id": match["fixture"]["id"],
                "date": match["fixture"]["date"],
                "home_team": match["teams"]["home"]["name"],
                "away_team": match["teams"]["away"]["name"],
                "home_goals": match["goals"]["home"],
                "away_goals": match["goals"]["away"],
                "season": f"{season}/{season+1}"
            }
            all_matches.append(match_info)

    # Convert to DataFrame and save CSV
    df = pd.DataFrame(all_matches)
    output_path = os.path.join(output_dir, f"{league_name}.csv")
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f" Saved {output_path}")
