from flask import Flask, render_template, request, jsonify
from math import isfinite
from datetime import date, timedelta
import os
import requests

app = Flask(__name__)
HTTP = requests.Session()
HTTP.headers.update({'User-Agent': 'JalaDrishtiAI/1.0 (community groundwater awareness prototype)'})

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'application': 'JalaDrishti AI'})

@app.route('/api/geocode')
def geocode():
    """Find a named place with OpenStreetMap Nominatim."""
    q = (request.args.get('q') or '').strip()
    if len(q) < 3:
        return jsonify({'error': 'Enter at least 3 characters.'}), 400
    try:
        r = HTTP.get('https://nominatim.openstreetmap.org/search', params={
            'q': q, 'format': 'jsonv2', 'limit': 6, 'addressdetails': 1,
            'countrycodes': 'in'
        }, timeout=12)
        r.raise_for_status()
        items = []
        for item in r.json():
            items.append({'name': item.get('display_name', q), 'lat': float(item['lat']), 'lon': float(item['lon'])})
        return jsonify({'results': items, 'source': 'OpenStreetMap Nominatim'})
    except requests.RequestException:
        return jsonify({'error': 'Place search is temporarily unavailable. You can select a point on the map or use GPS.'}), 503

@app.route('/api/location-details')
def location_details():
    """Reverse geocode and fetch previous complete calendar-year rainfall.
    SoilGrids is attempted only as an optional modelled source; if unavailable,
    the app explicitly reports that soil data could not be retrieved.
    """
    try:
        lat, lon = float(request.args.get('lat')), float(request.args.get('lon'))
        if not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError()
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid coordinates.'}), 400

    result = {'latitude': lat, 'longitude': lon, 'place_name': '',
              'rainfall_mm': None, 'rainfall_year': None,
              'soil': None, 'soil_note': 'Soil information is not available for this point from the connected dataset.',
              'geology': None, 'geology_note': 'A verified geological map layer is not connected yet. Please do not guess this value.'}

    try:
        r = HTTP.get('https://nominatim.openstreetmap.org/reverse', params={
            'lat': lat, 'lon': lon, 'format': 'jsonv2', 'zoom': 16, 'addressdetails': 1
        }, timeout=10)
        if r.ok:
            result['place_name'] = r.json().get('display_name', '')
    except requests.RequestException:
        pass

    # Last fully completed calendar year, so rainfall is not a partial-year total.
    today = date.today()
    year = today.year - 1
    start, end = f'{year}-01-01', f'{year}-12-31'
    try:
        r = HTTP.get('https://archive-api.open-meteo.com/v1/archive', params={
            'latitude': lat, 'longitude': lon, 'start_date': start, 'end_date': end,
            'daily': 'precipitation_sum', 'timezone': 'auto'
        }, timeout=15)
        r.raise_for_status()
        values = r.json().get('daily', {}).get('precipitation_sum', [])
        valid = [float(v) for v in values if v is not None]
        if len(valid) >= 300:
            result['rainfall_mm'] = round(sum(valid), 1)
            result['rainfall_year'] = year
    except (requests.RequestException, ValueError, TypeError):
        pass

    # SoilGrids REST v2.0 is beta and has had service interruptions. Attempt once;
    # only display values if the service returns a valid estimate.
    try:
        r = HTTP.get('https://rest.isric.org/soilgrids/v2.0/properties/query', params={
            'lon': lon, 'lat': lat, 'property': ['clay', 'sand', 'silt'],
            'depth': '0-5cm', 'value': 'mean'
        }, timeout=8)
        if r.ok:
            layers = r.json().get('properties', {}).get('layers', [])
            props = {}
            for layer in layers:
                depths = layer.get('depths') or []
                if depths:
                    raw = (depths[0].get('values') or {}).get('mean')
                    if raw is not None:
                        # SoilGrids clay/sand/silt values are g/kg; convert to percent.
                        props[layer.get('name')] = round(float(raw) / 10, 1)
            if len(props) == 3:
                result['soil'] = props
                result['soil_note'] = 'Modelled topsoil composition (0–5 cm) from SoilGrids; not a field soil test and not a borewell-depth indicator.'
    except (requests.RequestException, ValueError, TypeError):
        pass

    return jsonify(result)

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({'error': 'Please submit valid information.'}), 400
        lat, lon = float(data.get('latitude')), float(data.get('longitude'))
        if not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError('Select a valid location on the map first.')
        rainfall_raw = data.get('rainfall')
        rainfall = None if rainfall_raw in (None, '') else float(rainfall_raw)
        if rainfall is not None and (not isfinite(rainfall) or not 0 <= rainfall <= 5000):
            raise ValueError('Rainfall must be between 0 and 5000 mm.')
        observed_raw = data.get('observed_water_level')
        observed = None if observed_raw in (None, '') else float(observed_raw)
        if observed is not None and (not isfinite(observed) or not 0 <= observed <= 500):
            raise ValueError('Measured depth to water must be between 0 and 500 metres.')
        counts = {}
        for key in ('working_borewells', 'failed_borewells', 'nearby_water_sources'):
            value = int(data.get(key) or 0)
            if not 0 <= value <= 100000:
                raise ValueError('Please check nearby water-source counts.')
            counts[key] = value
        return jsonify({
            'status': 'success', 'location': str(data.get('village') or 'Selected map location')[:180],
            'latitude': lat, 'longitude': lon, 'measured_depth_to_water_m': observed,
            'measurement_date': str(data.get('measurement_date') or '')[:20],
            'rainfall_mm': rainfall, 'rainfall_year': data.get('rainfall_year'),
            'nearby_counts': counts,
            'report_note': 'This report uses the selected location and the available data entered or retrieved. No verified groundwater monitoring-well reading is connected in this prototype.',
            'water_level_note': 'No measured groundwater level is available for this exact location. A nearby monitoring station reading must be sourced and shown with its distance and measurement date. Do not treat an estimate as a measured level.',
            'borewell_guidance': 'This tool cannot decide yes or no, predict a safe drilling depth, or guarantee water. Before drilling, obtain a site-specific geophysical survey, check nearby well records and consult a qualified hydrogeologist. Check local permissions and groundwater rules.'
        })
    except (ValueError, TypeError, OverflowError) as exc:
        return jsonify({'error': str(exc) or 'Please check the entered information.'}), 400
    except Exception:
        app.logger.exception('Report failed')
        return jsonify({'error': 'Something went wrong. Please try again.'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
