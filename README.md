# PSL Analysis Application

A comprehensive web application for analyzing Pakistan Super League (PSL) cricket data from 2016 to 2025. This application provides detailed insights into team performances, batsman statistics, and bowler analytics through an interactive web interface and RESTful APIs.

## Features

- **Team Analysis**: Compare team performances, head-to-head statistics, and historical data
- **Batsman Statistics**: Detailed batting records, averages, strike rates, and performance metrics
- **Bowler Analytics**: Bowling statistics, economy rates, wicket-taking analysis, and performance trends
- **Interactive Dashboard**: Web-based interface for data visualization and exploration
- **RESTful APIs**: Programmatic access to all cricket data and analytics
- **Data Visualization**: Charts and graphs for better understanding of cricket statistics

## Technologies Used

- **Backend**: Python, FastAPI
- **Frontend**: HTML, CSS, JavaScript
- **Data Processing**: Pandas, NumPy
- **Web Framework**: FastAPI with Uvicorn
- **Data Source**: PSL Complete Dataset (2016-2025).csv

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd psl-analysis-application
   ```

2. Install dependencies:
   ```bash
   pip install -r requirement.txt
   ```

3. Ensure the dataset is in the correct location:
   - Place `PSL Complete Dataset (2016-2025).csv` in the `Dataset/` directory

## Usage

### Running the Application

Start the FastAPI server:
```bash
python main.py
```

The application will be available at `http://127.0.0.1:8000`

### API Endpoints

#### Teams
- `GET /api/teams/` - List all teams
- `GET /api/teams/{team_name}` - Get specific team details
- `GET /api/teams/{team1}/vs/{team2}` - Head-to-head comparison between two teams

#### Batsmen
- `GET /api/batsmen/{batsman_name}` - Get batsman statistics and details

#### Bowlers
- `GET /api/bowlers/{bowler_name}` - Get bowler statistics and details

### Web Interface

Access the dashboard at `http://127.0.0.1:8000` for an interactive web interface to explore the data.

## Project Structure

```
PSL Analysis Application/
├── main.py                 # FastAPI application entry point
├── psl_dashboard.py        # Dashboard logic
├── analysis.py             # Data analysis scripts
├── analysis.ipynb          # Jupyter notebook for analysis
├── requirement.txt         # Python dependencies
├── README.md               # Project documentation
├── Dataset/
│   └── PSL Complete Dataset (2016-2025).csv
├── app/
│   ├── APIs/
│   │   ├── batsman.py      # Batsman API endpoints
│   │   ├── bowler.py       # Bowler API endpoints
│   │   └── team.py         # Team API endpoints
│   ├── services/
│   │   ├── batsman_services.py
│   │   ├── bowler_services.py
│   │   └── team_services.py
│   ├── data/
│   │   └── psl_loader.py   # Data loading utilities
│   ├── utils/
│   │   └── encoder.py      # Data encoding utilities
│   └── front end/
│       └── index.html      # Web interface
```

## Data Source

The application uses the PSL Complete Dataset covering seasons from 2016 to 2025, containing comprehensive match data, player statistics, and team performances.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

