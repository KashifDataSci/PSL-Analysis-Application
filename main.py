from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.APIs.team import router as team_router
from app.APIs.batsman import router as batsman_router
from app.APIs.bowler import router as bowler_router

app = FastAPI(title="PSL Analysis API", description="API for Pakistan Super League cricket analysis", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(team_router, prefix="/api/teams", tags=["Teams"])
app.include_router(batsman_router, prefix="/api/batsmen", tags=["Batsmen"])
app.include_router(bowler_router, prefix="/api/bowlers", tags=["Bowlers"])

# Mount static files for front end
app.mount("/", StaticFiles(directory="app/front end", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)