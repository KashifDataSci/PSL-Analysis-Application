from fastapi import APIRouter, HTTPException
from app.services.bowler_services import bowlerRecord
from app.data.psl_loader import df

router = APIRouter()

@router.get("/{bowler_name}")
async def get_bowler_record(bowler_name: str):
    """Get bowling record for a bowler"""
    # Check if bowler exists
    all_bowlers = df["bowler"].unique()
    if bowler_name not in all_bowlers:
        raise HTTPException(status_code=404, detail="Bowler not found")
    record = bowlerRecord(bowler_name)
    return record