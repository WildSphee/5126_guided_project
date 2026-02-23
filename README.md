# NBA Player Salary Analytics — BT5126 Guided Project

**Course**: BT5126 Hands-on with Business Analytics | **Term**: Spring 2026 | **Due**: March 9, 2026

## Business Question

> What factors determine the high salaries of NBA basketball players, and how much should a team pay for a new player given the player's record?

## Project Structure

```text
5126_guided_project/
├── notebooks/
│   └── guided_project.ipynb   # Main deliverable — Parts A, B, C
├── src/
│   └── skydriver/
│       ├── __init__.py
│       ├── scraper.py          # BeautifulSoup4 scraper for basketball-reference.com
│       └── utils.py            # Data-cleaning helpers
├── data/
│   ├── raw/                    # Scraped CSVs (players, stats, salaries, teams)
│   └── processed/
│       └── master.csv          # Cleaned, merged analytical dataset
├── pyproject.toml
├── poetry.lock
└── venv/                       # Pre-existing virtual environment
```

## Setup

```bash
# Activate the existing virtual environment
source venv/bin/activate

# Ensure Poetry uses the venv (not its own env)
poetry config virtualenvs.create false

# Install all dependencies
poetry install
```

## Running the Notebook

```bash
source venv/bin/activate
jupyter notebook notebooks/guided_project.ipynb
# In Jupyter: Kernel → Restart & Run All
```

## Parts

| Part | Description | Points |
|------|-------------|--------|
| **A** | Web Scraping — collect player profiles, stats, salaries, team data | 30 |
| **B** | Data Preparation & Description — clean, merge, descriptive statistics | 20 |
| **C** | Data Analytics — clustering, regression, panel analysis, interpretation | 50 |

## Scraping Notes

- **DOWNLOAD_DELAY = 3**: All HTTP requests include a 3-second delay
- **ROBOTSTXT_OBEY = True**: Only robots.txt-permitted paths are fetched
- **Data range**: 2014/15 – 2023/24 seasons (2024/25 treated as "most current")
- Live scraping cells in Part A are **commented out** — uncomment to re-scrape

## Data Files

After scraping, `data/raw/` contains:
- `players.csv` — player profiles
- `player_stats.csv` — per-season performance statistics
- `player_salaries.csv` — salary history
- `teams.csv` — franchise information
- `team_stats.csv` — team seasonal records

## Key Dependencies

- `pandas`, `numpy` — data manipulation
- `beautifulsoup4`, `requests`, `lxml` — web scraping
- `scikit-learn` — k-means clustering
- `statsmodels` — OLS regression, diagnostics
- `linearmodels` — panel data (fixed/random effects)
- `matplotlib`, `seaborn` — visualisation
- `scipy` — statistical tests
