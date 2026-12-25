# JalaDrishti AI — starter prototype

A Flask + HTML/CSS/JavaScript web application for a groundwater-potential project.

## Run in VS Code

1. Install Python 3.10 or later.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   Windows:
   ```bash
   py -m venv venv
   venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the app:
   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## Project structure

```text
JalaDrishti_AI/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── app.js
```

## Important scientific limitation

The current `/api/predict` endpoint uses a transparent, illustrative weighted score. It is
NOT a trained machine-learning model, does not download satellite imagery, and does not
measure groundwater. It is only a UI/backend prototype to demonstrate the workflow.

For a research-grade version:
- Obtain verified borewell yield, depth-to-water, geology, soil, rainfall and recharge records.
- Use dated, georeferenced observations and keep independent locations/years for testing.
- Add satellite-derived layers (for example, land cover, vegetation and terrain), GIS processing,
  and official groundwater datasets/APIs where licensing and access permit.
- Train and validate a spatial ML model (such as Random Forest or XGBoost) against measured
  groundwater outcomes. Report uncertainty and regional limitations.
- Do not recommend a drilling site solely from this prototype. Consult a qualified
  hydrogeologist and local authorities.

The map uses OpenStreetMap tiles and Leaflet from public CDNs, so an internet connection
is required for the map and web fonts.
