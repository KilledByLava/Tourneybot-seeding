import csv
import sys
import requests

API_BASE = 'https://balatromp.com/api/proxy'
MOD_ID = 'MultiplayerPvP'
GAME_MODE = 'ranked:pvp_ranked_expanded'  # Expanded Ranked
TABLE_PATH = 'main.csv'
TIMEOUT = 30


def get(path, **params):
  response = requests.get(API_BASE + path, params=params, timeout=TIMEOUT)
  response.raise_for_status()
  return response.json()


# Find the current season
seasons = get('/stats/seasons')
season_id = seasons.get('current')
if season_id is None:
  sys.exit("Could not determine the current season.")
season_name = next((s.get('name') for s in seasons.get('seasons', []) if s.get('id') == season_id), season_id)
print("Using current season: " + str(season_name) + " (id " + str(season_id) + ")")

# Pull every page of the Expanded Ranked leaderboard
entries = []
page = 1
total_pages = 1
while page <= total_pages:
  data = get('/stats/leaderboard', modId=MOD_ID, gameMode=GAME_MODE, season=season_id, page=page)
  total_pages = data.get('totalPages') or 1
  entries.extend(data.get('entries', []))
  print("Page " + str(page) + "/" + str(total_pages) + " received (" + str(len(entries)) + " players)")
  page += 1

entries.sort(key=lambda e: e.get('rank', 0))

data = [['Player', 'User ID', 'Score']]
for number, i in enumerate(entries, start=1):
  user = str('a') * number
  data.append([user, i.get('displayName'), float(i.get('rating'))])

print("Starting to write data...")
with open(TABLE_PATH, mode = 'w', newline = '', encoding = 'utf-8') as file:
  writer = csv.writer(file)
  writer.writerows(data)

b = input("Finished! Wrote " + str(len(entries)) + " players to " + TABLE_PATH + ". Press Enter to close this window.")
