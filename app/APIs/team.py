from fastapi import APIRouter, HTTPException
from app.services.team_services import teams, team_vs_team, allRecord, teamAPI
from app.data.psl_loader import df

router = APIRouter()

@router.get("/")
async def get_teams():
    """Get list of all teams in PSL"""
    return teams()

@router.get("/{team_name}")
async def get_team_record(team_name: str):
    """Get overall record and against each team for a specific team"""
    # Check if team exists
    all_teams = df["batting_team"].unique()
    if team_name not in all_teams:
        raise HTTPException(status_code=404, detail="Team not found")
    return teamAPI(team_name)

@router.get("/{team1}/vs/{team2}")
async def get_team_vs_team(team1: str, team2: str):
    """Get head-to-head record between two teams"""
    all_teams = df["batting_team"].unique()
    if team1 not in all_teams or team2 not in all_teams:
        raise HTTPException(status_code=404, detail="One or both teams not found")
    if team1 == team2:
        raise HTTPException(status_code=400, detail="Teams must be different")
    return team_vs_team(team1, team2)