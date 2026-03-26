import requests
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os

# Set Seaborn style
sns.set(style="whitegrid")

# Create plots directory if it doesn't exist

os.makedirs("plots", exist_ok=True)

def fetch_data(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching data from {url}: {e}")
        return None

def print_table(data, headers):
    if not data:
        print("No data to display.")
        return
    # Calculate column widths
    col_widths = [max(len(str(row.get(h, ''))) for row in data) + 2 for h in headers]
    col_widths = [max(w, len(h)) for w, h in zip(col_widths, headers)]
    # Print header
    header = " | ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    print(header)
    print("-" * len(header))
    # Print rows
    for row in data:
        row_str = " | ".join(str(row.get(h, '')).ljust(w) for h, w in zip(headers, col_widths))
        print(row_str)

def main():
    base_url = "http://127.0.0.1:8000"
    while True:
        print("\nPSL Analysis Dashboard")
        print("1. Team Record")
        print("2. Team vs Team")
        print("3. Batsman Record")
        print("4. Bowler Record")
        print("5. Exit")
        choice = input("Choose an option (1-5): ").strip()
        if choice == '1':
            # Team Record
            teams_data = fetch_data(f"{base_url}/api/teams/")
            if not teams_data:
                continue
            teams = teams_data.get("teams", [])
            print("Available teams:")
            for team in teams:
                print(f"  - {team}")
            team_name = input("Enter team name: ").strip()
            if team_name not in teams:
                print("Invalid team name.")
                continue
            data = fetch_data(f"{base_url}/api/teams/{requests.utils.quote(team_name)}")
            if not data:
                continue
            team_key = list(data.keys())[0]
            overall = data[team_key]["overall"]
            print(f"\nOverall Record for {team_key}:")
            print_table([overall], ["matchesPlayed", "won", "loss", "finalsWon"])
            # Bar chart: Wins vs Losses
            plt.figure(figsize=(6, 4))
            plt.bar(["Wins", "Losses"], [overall["won"], overall["loss"]], color=['green', 'red'])
            plt.title(f"{team_key} - Wins vs Losses")
            plt.ylabel("Count")
            plt.show()
        elif choice == '2':
            # Team vs Team
            teams_data = fetch_data(f"{base_url}/api/teams/")
            if not teams_data:
                continue
            teams = teams_data.get("teams", [])
            print("Available teams:")
            for team in teams:
                print(f"  - {team}")
            team1 = input("Enter first team name: ").strip()
            team2 = input("Enter second team name: ").strip()
            if team1 not in teams or team2 not in teams or team1 == team2:
                print("Invalid team names or same team.")
                continue
            data = fetch_data(f"{base_url}/api/teams/{requests.utils.quote(team1)}/vs/{requests.utils.quote(team2)}")
            if not data:
                continue
            print(f"\nHead-to-Head: {team1} vs {team2}")
            print_table([data], ["TotalMatches", team1, team2, "NoResult"])
            # Bar chart: Wins + No Results
            plt.figure(figsize=(6, 4))
            plt.bar([f"{team1} Wins", f"{team2} Wins", "No Result"], [data[team1], data[team2], data["NoResult"]], color=['blue', 'orange', 'gray'])
            plt.title(f"{team1} vs {team2} - Wins and No Results")
            plt.ylabel("Count")
            plt.show()
        elif choice == '3':
            # Batsman Record
            batsman_name = input("Enter batsman name: ").strip()
            data = fetch_data(f"{base_url}/api/batsmen/{requests.utils.quote(batsman_name)}")
            if not data:
                continue
            print(f"\nRecord for Batsman: {batsman_name}")
            print_table([data], ["innings", "runs", "average", "strikeRate", "fours", "sixes", "highestScore", "fifties", "hundreds", "notOuts", "mom"])
            # Bar chart: Runs, Fours, Sixes
            plt.figure(figsize=(6, 4))
            plt.bar(["Runs", "Fours", "Sixes"], [data["runs"], data["fours"], data["sixes"]], color=['purple', 'cyan', 'magenta'])
            plt.title(f"{batsman_name} - Runs, Fours, Sixes")
            plt.ylabel("Count")
            plt.show()
        elif choice == '4':
            # Bowler Record
            bowler_name = input("Enter bowler name: ").strip()
            data = fetch_data(f"{base_url}/api/bowlers/{requests.utils.quote(bowler_name)}")
            if not data:
                continue
            print(f"\nRecord for Bowler: {bowler_name}")
            print_table([data], ["innings", "wickets", "economy", "average", "strikeRate", "fours_conceded", "sixes_conceded", "best_figure", "3+W_matches", "mom"])
            # Bar chart: Wickets and Economy
            plt.figure(figsize=(6, 4))
            plt.bar(["Wickets", "Economy"], [data["wickets"], data["economy"]], color=['red', 'yellow'])
            plt.title(f"{bowler_name} - Wickets and Economy")
            plt.ylabel("Value")
            plt.show()
        elif choice == '5':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please select 1-5.")

if __name__ == "__main__":
    main()