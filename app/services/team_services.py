import json
from app.data.psl_loader import df, matches
from app.utils.encoder import NpEncoder

def teams():
    return {"teams": sorted(df["batting_team"].unique())}

def team_vs_team(team1, team2):
    # Get match_ids where both teams played
    match_ids = df[((df.batting_team == team1) & (df.bowling_team == team2)) |
                    ((df.batting_team == team2) & (df.bowling_team == team1))].match_id.unique()
    relevant_matches = matches[matches.match_id.isin(match_ids)]
    total = len(relevant_matches)
    won1 = (relevant_matches.winner == team1).sum()
    won2 = (relevant_matches.winner == team2).sum()

    return {
        "TotalMatches": total,
        team1: int(won1),
        team2: int(won2),
        "NoResult": int(total - (won1 + won2))
    }



def allRecord(team):
    df_team = df[(df.batting_team == team) | (df.bowling_team == team)]

    total = df_team.match_id.nunique()
    won = matches[matches.winner == team].shape[0]

    finalsWon = matches[
        (matches.winner == team) &
        (matches.match_type.str.contains("Final", case=False, na=False))
    ].shape[0]

    return {
        "matchesPlayed": total,
        "won": int(won),
        "loss": int(total - won),
        "finalsWon": int(finalsWon)
    }


def teamAPI(team):
    overall = allRecord(team)
    all_teams = sorted(df.batting_team.unique())
    against = {t: team_vs_team(team, t) for t in all_teams if t != team}

    return {team: {"overall": overall, "against": against}}
