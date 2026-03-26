import pandas as pd
import numpy as np
import json

# Custom JSON encoder to handle numpy types
class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NpEncoder, self).default(obj)

# Load PSL dataset
df = pd.read_csv("Dataset/PSL Complete Dataset (2016-2025).csv")

# Fill not out status
df["player_dismissed_status"] = df["player_dismissed"].fillna("not out")

# Group to get match-level data
matches = df.groupby("match_id").agg({
    'date':'first',
    'season':'first',
    'venue':'first',
    'winner':'first',
    'win_by':'first',
    'match_type':'first',
    'player_of_match':'first',
    'umpire_1':'first',
    'umpire_2':'first'
}).reset_index()

# List of teams
def teams():
    teams_list = sorted(df["batting_team"].unique())
    return {"teams": teams_list}

# Team vs team analysis
def team1vsteam2(team1, team2):
    df_match = df[((df.batting_team == team1) & (df.bowling_team == team2)) |
                  ((df.batting_team == team2) & (df.bowling_team == team1))].copy()
    total = df_match.match_id.nunique()
    won1 = matches[(matches.match_id.isin(df_match.match_id.unique())) & (matches.winner == team1)].shape[0]
    won2 = matches[(matches.match_id.isin(df_match.match_id.unique())) & (matches.winner == team2)].shape[0]
    no_result = total - (won1 + won2)
    return {'TotalMatches': total, team1: won1, team2: won2, 'NoResult': no_result}

# Overall team record
def allRecord(team):
    df_team = df[(df.batting_team == team) | (df.bowling_team == team)].copy()
    total = df_team.match_id.nunique()
    won = matches[matches.winner == team].shape[0]
    loss = total - won
    finals = df_team[df_team.match_type == 'Final'].match_id.nunique()
    return {'matchesPlayed': total, 'won': won, 'loss': loss, 'finalsWon': finals}

# Team API
def teamAPI(team):
    overall = allRecord(team)
    all_teams = sorted(df["batting_team"].unique())
    against = {t: team1vsteam2(team, t) for t in all_teams if t != team}
    return json.dumps({team: {'overall': overall, 'against': against}}, cls=NpEncoder)

# Batsman record
def batsmanRecord(batsman, df):
    if df.empty:
        return {}
    dfb = df[df.batter == batsman].copy()
    innings = dfb.match_id.nunique()
    runs = dfb.batsman_runs.sum()
    balls = dfb[dfb.extras_type != 'wides'].shape[0]
    outs = df[df.player_dismissed == batsman].shape[0]
    avg = runs / outs if outs else np.inf
    sr = (runs / balls) * 100 if balls else 0
    fours = dfb[dfb.batsman_runs == 4].shape[0]
    sixes = dfb[dfb.batsman_runs == 6].shape[0]
    gb = dfb.groupby('match_id')['batsman_runs'].sum()
    highest = gb.max()
    hs_match = gb.idxmax()
    highest_score = f"{int(highest)}*" if (df[df.match_id == hs_match]['player_dismissed'] != batsman).any() else int(highest)
    fifties = gb[(gb >= 50) & (gb < 100)].shape[0]
    hundreds = gb[gb >= 100].shape[0]
    not_outs = innings - outs
    mom = dfb[dfb.player_of_match == batsman].match_id.nunique()
    return {
        'innings': innings, 'runs': int(runs), 'average': avg, 'strikeRate': sr,
        'fours': int(fours), 'sixes': int(sixes), 'highestScore': highest_score,
        'fifties': fifties, 'hundreds': hundreds, 'notOuts': not_outs, 'mom': mom
    }

def batsmanVsTeam(batsman, team):
    df_team = df[df.bowling_team == team].copy()
    return batsmanRecord(batsman, df_team)

def batsmanAPI(batsman):
    df_filtered = df[df.match_type != 'Super Over']  # exclude super overs
    self_record = batsmanRecord(batsman, df_filtered)
    all_teams = df.batting_team.unique()
    against = {t: batsmanVsTeam(batsman, t) for t in all_teams}
    return json.dumps({batsman: {'all': self_record, 'against': against}}, cls=NpEncoder)

# Bowler analysis
def bowlerRun(row):
    return 0 if row['extras_type'] in ['legbye', 'bye', 'penalty'] else row['total_runs']

df['bowler_run'] = df.apply(bowlerRun, axis=1)

def bowlerWicket(row):
    return 1 if row['dismissal_kind'] in ['caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket'] else 0

df['isBowlerWicket'] = df.apply(bowlerWicket, axis=1)

def bowlerRecord(bowler):
    dfb = df[df.bowler == bowler].copy()
    innings = dfb.match_id.nunique()
    balls = dfb[~dfb.extras_type.isin(['wides', 'noball'])].shape[0]
    runs = dfb.bowler_run.sum()
    eco = (runs / balls * 6) if balls else 0
    wickets = dfb.isBowlerWicket.sum()
    avg = (runs / wickets) if wickets else np.inf
    sr = (balls / wickets) * 100 if wickets else np.nan
    fours = dfb[dfb.batsman_runs == 4].shape[0]
    sixes = dfb[dfb.batsman_runs == 6].shape[0]
    gb = dfb.groupby('match_id').sum()
    w3 = gb[gb.isBowlerWicket >= 3].shape[0]
    best = gb.sort_values(['isBowlerWicket', 'bowler_run'], ascending=[False, True])[['isBowlerWicket', 'bowler_run']].head(1)
    best_figure = f"{int(best['isBowlerWicket'].values[0])}/{int(best['bowler_run'].values[0])}" if not best.empty else np.nan
    mom = dfb[dfb.player_of_match == bowler].match_id.nunique()
    return {
        'innings': innings, 'wickets': int(wickets), 'economy': eco, 'average': avg,
        'strikeRate': sr, 'fours_conceded': fours, 'sixes_conceded': sixes,
        'best_figure': best_figure, '3+W_matches': w3, 'mom': mom
    }

def bowlerVsTeam(bowler, team):
    df_team = df[df.batting_team == team].copy()
    return bowlerRecord(bowler)

def bowlerAPI(bowler):
    df_filtered = df[df.match_type != 'Super Over']
    self_record = bowlerRecord(bowler)
    all_teams = df.batting_team.unique()
    against = {t: bowlerVsTeam(bowler, t) for t in all_teams}
    return json.dumps({bowler: {'all': self_record, 'against': against}}, cls=NpEncoder)

# Import for plotting
import matplotlib.pyplot as plt
import seaborn as sns

# Function to plot team record
def plot_team_record(team):
    record = allRecord(team)
    labels = ['Wins', 'Losses']
    values = [record['won'], record['loss']]
    colors = ['#28a745', '#dc3545']

    plt.figure(figsize=(6,4))
    sns.barplot(x=labels, y=values, palette=colors)
    plt.title(f'{team} Record')
    plt.ylabel('Count')
    plt.show()

# Function to plot team vs team
def plot_team_vs_team(team1, team2):
    data = team1vsteam2(team1, team2)
    labels = [f'{team1} Wins', f'{team2} Wins', 'No Result']
    values = [data[team1], data[team2], data['NoResult']]
    colors = ['#007bff', '#28a745', '#6c757d']

    plt.figure(figsize=(6,4))
    sns.barplot(x=labels, y=values, palette=colors)
    plt.title(f'{team1} vs {team2}')
    plt.ylabel('Matches')
    plt.show()

# Function to plot batsman stats
def plot_batsman_stats(batsman):
    stats = batsmanRecord(batsman, df)
    labels = ['Runs', 'Fours', 'Sixes']
    values = [stats['runs'], stats['fours'], stats['sixes']]
    colors = ['#0d6efd', '#198754', '#ffc107']

    plt.figure(figsize=(6,4))
    sns.barplot(x=labels, y=values, palette=colors)
    plt.title(f'{batsman} Stats')
    plt.ylabel('Count')
    plt.show()

# Function to plot bowler stats
def plot_bowler_stats(bowler):
    stats = bowlerRecord(bowler)
    labels = ['Wickets', 'Economy']
    values = [stats['wickets'], stats['economy']]
    colors = ['#dc3545', '#6c757d']

    plt.figure(figsize=(6,4))
    sns.barplot(x=labels, y=values, palette=colors)
    plt.title(f'{bowler} Stats')
    plt.ylabel('Value')
    plt.show()
