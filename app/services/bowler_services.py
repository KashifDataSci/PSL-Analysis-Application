import numpy as np
import json
from app.data.psl_loader import df
from app.utils.encoder import NpEncoder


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
    dfb = df_team[df_team.bowler == bowler].copy()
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

def bowlerAPI(bowler):
    df_filtered = df[df.match_type != 'Super Over']
    self_record = bowlerRecord(bowler)
    all_teams = df.batting_team.unique()
    against = {t: bowlerVsTeam(bowler, t) for t in all_teams}
    return {bowler: {'all': self_record, 'against': against}}
