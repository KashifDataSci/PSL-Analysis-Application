from fastapi import APIRouter, HTTPException
from app.services.batsman_services import batsmanRecordOverall, batsmanRecordVsTeam
from app.data.psl_loader import df

router = APIRouter()

@router.get("/{batsman_name}")
async def get_batsman_overall_record(batsman_name: str):
    """Get overall batting record for a batsman"""
    # Check if batsman exists
    all_batsmen = df["batter"].unique()
    if batsman_name not in all_batsmen:
        raise HTTPException(status_code=404, detail="Batsman not found")
    record = batsmanRecordOverall(batsman_name, df)
    if not record:
        raise HTTPException(status_code=404, detail="No records found for batsman")
    return record

@router.get("/{batsman_name}/vs/{team_name}")
async def get_batsman_vs_team(batsman_name: str, team_name: str):
    """Get batting record for a batsman against a specific team"""
    all_batsmen = df["batter"].unique()
    all_teams = df["bowling_team"].unique()
    if batsman_name not in all_batsmen:
        raise HTTPException(status_code=404, detail="Batsman not found")
    if team_name not in all_teams:
        raise HTTPException(status_code=404, detail="Team not found")
    record = batsmanRecordVsTeam(batsman_name, team_name, df)
    if not record:
        raise HTTPException(status_code=404, detail="No records found for batsman vs team")
    return record