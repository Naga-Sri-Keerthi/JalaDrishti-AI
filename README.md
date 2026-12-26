# JalaDrishti AI — Location-first community groundwater explorer

A Flask prototype for apartments, homes, farms and communities. It supports place search, GPS, a satellite/street map, automatic coordinate lookup, previous-complete-year rainfall retrieval, optional SoilGrids topsoil properties, Telugu/Hindi/English interface text and browser speech output/input.

## Run locally

```bash
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in a browser. For phone testing on the same Wi-Fi, open `http://YOUR-COMPUTER-LAN-IP:5000` on the phone while the Flask server is running. GPS generally requires HTTPS on phones; localhost is treated as a secure context on the computer.

## Data behaviour and important limitations

- Place search and reverse geocoding use OpenStreetMap Nominatim. Use it responsibly; it is a community service with usage limits.
- Satellite tiles use Esri World Imagery; street tiles use OpenStreetMap. Internet is required.
- Rainfall is requested from the Open-Meteo Archive API for the previous complete calendar year, not the current partial year.
- SoilGrids is queried for modelled 0–5 cm clay/sand/silt percentages when its beta service responds. It may be unavailable or return no data, especially in urban locations. It is not a field test and does not determine groundwater depth.
- Geology is deliberately marked unavailable because a verified local geological dataset is not configured. Do not infer geology from the satellite image.
- This prototype does not connect to CGWB/state groundwater monitoring-well observations, so it does not invent a measured water level. A real reading must include station, date, depth-to-water and distance from the searched property.
- Borewell suitability and drilling depth cannot be decided from this prototype. Site-specific geophysical investigation, hydrogeologist review and local permissions are required.
- Voice recognition depends on browser support. Speech synthesis voices depend on the device/browser. English, Telugu and Hindi UI translations are included; other language support requires reviewed translations and appropriate speech voices.

## Deployment

Use a production WSGI server, for example `gunicorn app:app --bind 0.0.0.0:$PORT`. Keep API credentials out of source control. All map and data services require an internet connection.
