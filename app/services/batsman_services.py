import numpy as np
import json
from app.data.psl_loader import df
from app.utils.encoder import NpEncoder


def batsmanRecordVsTeam(batsman, team, df):
    """
    Compute PSL batsman stats against a specific team.
    
    Parameters:
        batsman (str): Name of the batsman
        team (str): Opponent bowling team
        df (DataFrame): PSL ball-by-ball dataframe
    
    Returns:
        dict: Batsman statistics against the team
    """

    # Filter data for this batsman vs specific team
    dfb = df[(df['batter'] == batsman) & (df['bowling_team'] == team)]
    
    if dfb.empty:
        return {}  # No data available

    # Total innings played (number of matches)
    innings = dfb['match_id'].nunique()

    # Total runs scored
    runs = dfb['batsman_runs'].sum()

    # Legal balls faced (exclude wides)

    balls = dfb[dfb['extras_type'] != 'wides'].shape[0]

    # Times dismissed

    outs = df[(df['player_dismissed'] == batsman) & (df['bowling_team'] == team)].shape[0]

    # Batting average

    avg = runs / outs if outs else float('inf')

    # Strike rate
    strike_rate = (runs / balls) * 100 if balls else 0

    # Boundaries

    fours = dfb[dfb['batsman_runs'] == 4].shape[0]
    sixes = dfb[dfb['batsman_runs'] == 6].shape[0]

    # Return clean stats dictionary

    return {
        'innings': int(innings),
        'runs': int(runs),
        'average': float(avg),
        'strikeRate': float(strike_rate),
        'fours': int(fours),
        'sixes': int(sixes)
    }


# Batsman overall record

def batsmanRecordOverall(batsman, df):
    """
    Compute overall PSL stats for a batsman across all matches.

    Parameters:
        batsman (str): Name of the batsman
        df (DataFrame): PSL ball-by-ball dataframe

    Returns:
        dict: Overall statistics of the batsman
    """

    # Filter data for the batsman
    
    dfb = df[df['batter'] == batsman]

    if dfb.empty:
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
    return batsmanRecordOverall(batsman, df_team)

def batsmanAPI(batsman):
    df_filtered = df[df.match_type != 'Super Over']  # exclude super overs
    self_record = batsmanRecordOverall(batsman, df_filtered)
    all_teams = df.batting_team.unique()
    against = {t: batsmanVsTeam(batsman, t) for t in all_teams}
    return {batsman: {'all': self_record, 'against': against}}
