# ZomatoSales — Restaurant Recommender

A simple Flask web app that recommends restaurants based on dishes you crave, budget range, and location. It serves a clean front-end (HTML/CSS) and a JSON API that returns the top matches computed from preprocessed Zomato data.

## Overview
- Frontend: Modern UI in `server/templates/index.html` styled by `server/static/styles.css`
- Backend: Flask app in `server/app.py` exposing `/` and `/recommend`
- Data/Artifacts: Processed features saved in `server/artifacts/` (e.g., `df8.csv`, `vectorizer.pkl`) derived from the notebook
- Notebook: End-to-end data cleaning and feature engineering in `model/model.ipynb`

## Project Structure
```
ZomatoSales/
├─ data/
│  └─ zomato.csv
├─ model/
│  └─ model.ipynb
├─ server/
│  ├─ app.py
│  ├─ util.py
│  ├─ requirements.txt
│  ├─ artifacts/
│  │  ├─ df8.csv
│  │  ├─ df8.pkl
│  │  ├─ vectorizer.pkl
│  │  └─ scaler.pkl
│  ├─ static/
│  │  └─ styles.css
│  └─ templates/
│     └─ index.html
└─ README.md
```

## Prerequisites
- Python 3.10+ (tested on 3.13)
- pip
- Windows PowerShell (commands below use PowerShell)

## Setup (Windows)
Option A: Use the repo-local virtual environment
```powershell
# From the repo root
python -m venv .venv
.\.venv\Scripts\Activate
pip install -r server\requirements.txt
```

Option B: Use an existing Python environment
```powershell
pip install -r server\requirements.txt
```

## Run the Web App
```powershell
# From the repo root (with venv activated if you created one)
python server\app.py
```
Then open http://127.0.0.1:5000 in your browser.

## API
### POST /recommend
Returns top restaurant matches based on user preferences.

Request JSON body:
```json
{
  "dishes": "biryani, kebab, chicken",
  "budget_min": 300,
  "budget_max": 800,
  "location": "Indiranagar"
}
```

Example (PowerShell using curl):
```powershell
curl -X POST "http://127.0.0.1:5000/recommend" ^
  -H "Content-Type: application/json" ^
  -d "{\"dishes\":\"biryani, kebab, chicken\",\"budget_min\":300,\"budget_max\":800,\"location\":\"Indiranagar\"}"
```

Response shape:
```json
{
  "results": [
    {
      "name": "Restaurant Name",
      "location": "Indiranagar",
      "rating": 4.2,
      "online_order": true,
      "approx_cost": 600,
      "tags": ["Biryani", "Kebab", "Chicken"]
    }
  ]
}
```
Note: The UI currently hides cost in the results; the API may still include `approx_cost`.

## Frontend
- Form fields: dishes (comma-separated), budget min/max, location
- Submits to `/recommend` and renders results dynamically
- Static CSS is loaded via Flask’s `url_for('static', ...)`

## Data + Notebook Pipeline
- Source dataset: `data/zomato.csv`
- The notebook `model/model.ipynb` cleans ratings, normalizes text, builds TF‑IDF features, adds cuisine/location features, and saves artifacts.
- Artifacts written to `server/artifacts/` (e.g., `df8.csv`, `vectorizer.pkl`, `scaler.pkl`). The backend prefers `df8.csv` and will fall back to `data/zomato.csv` if missing.

Tips for running the notebook:
- Ensure the working directory so reads/writes resolve correctly. If a cell uses `pd.read_csv("zomato.csv")`, run the notebook from the repo root or update the path to `data/zomato.csv`.
- Install any required libraries (e.g., scikit-learn) if you re-execute feature engineering cells.

## Troubleshooting
- Port in use: Change the port in `server/app.py` or free the port.
- OneDrive paths: Long or synced paths can sometimes cause permission issues; running from a non-synced folder can help.
- Static files not loading: Verify `template_folder` and `static_folder` in `app.py` and ensure `index.html` uses `url_for('static', filename='styles.css')`.
- No results: Loosen filters (budget or location spelling) or try broader dish keywords.

## Future Improvements
- Fuzzy matching for locations and dish keywords in the API
- Pagination and richer metadata in results
- Dockerfile and simple deployment guide

## Credits
- Dataset derived from Zomato restaurant data (for learning purposes).
