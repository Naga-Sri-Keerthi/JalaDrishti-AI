
from flask import Flask, render_template, request, jsonify
import os
import webbrowser
from threading import Timer
from math import isfinite

app = Flask(__name__)

# ---------------------------------------
# HOME PAGE
# ---------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------------------
# HEALTH CHECK
# ---------------------------------------

@app.route("/health")
def health():
    return jsonify({
        "status": "success",
        "application": "JalaDrishti AI",
        "message": "Server is running successfully"
    })


# ---------------------------------------
# GROUNDWATER PREDICTION
# ---------------------------------------

def calculate_groundwater_potential(data):

    rainfall = float(data.get("rainfall", 0))

    working = int(data.get("working_borewells", 0))
    failed = int(data.get("failed_borewells", 0))

    nearby = int(data.get("nearby_water_sources", 0))

    soil = data.get("soil", "unknown").lower()
    geology = data.get("geology", "unknown").lower()

    # Initial illustrative scoring model
    score = 35

    # Rainfall contribution
    score += min(rainfall / 12, 25)

    # Soil contribution
    soil_scores = {
        "alluvial": 18,
        "black": 12,
        "red": 10,
        "sandy": 8,
        "rocky": 4,
        "unknown": 0
    }

    score += soil_scores.get(soil, 0)

    # Geological contribution
    geology_scores = {
        "weathered/fractured rock": 15,
        "alluvial deposits": 18,
        "hard rock": 5,
        "basalt": 8,
        "unknown": 0
    }

    score += geology_scores.get(geology, 0)

    # Borewell information
    score += min(working * 2, 12)
    score += min(nearby * 2, 8)

    # Failed borewell penalty
    score -= min(failed * 3, 24)

    # Keep score between 0 and 100
    score = max(0, min(100, score))
    score = round(score, 2)

    # Classification
    if score >= 65:

        potential = "Higher"
        shortage_risk = "Lower"

        recommendation = (
            "Promising indicators are present. "
            "Consult a groundwater expert before drilling."
        )

    elif score >= 40:

        potential = "Moderate"
        shortage_risk = "Moderate"

        recommendation = (
            "Conditions are mixed. A professional "
            "groundwater survey is recommended."
        )

    else:

        potential = "Lower"
        shortage_risk = "Higher"

        recommendation = (
            "The supplied indicators suggest caution. "
            "Seek a professional groundwater assessment."
        )

    return {
        "score": score,
        "potential": potential,
        "shortage_risk": shortage_risk,
        "recommendation": recommendation
    }


# ---------------------------------------
# PREDICTION API
# ---------------------------------------

@app.route("/api/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Please provide valid JSON data."
            }), 400

        village = str(data.get("village", "")).strip()

        if not village:
            return jsonify({
                "error": "Please enter your village name."
            }), 400

        rainfall = float(data.get("rainfall", 0))

        latitude = float(data.get("latitude", 0))
        longitude = float(data.get("longitude", 0))

        working = int(data.get("working_borewells", 0))
        failed = int(data.get("failed_borewells", 0))
        nearby = int(data.get("nearby_water_sources", 0))

        numbers = [
            rainfall, latitude, longitude,
            working, failed, nearby
        ]

        if not all(isfinite(value) for value in numbers):
            raise ValueError("Invalid numerical values.")

        if not 0 <= rainfall <= 5000:
            raise ValueError("Rainfall must be between 0 and 5000 mm.")

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude.")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude.")

        if any(value < 0 for value in [working, failed, nearby]):
            raise ValueError("Borewell and water-source counts cannot be negative.")

        if any(value > 100000 for value in [working, failed, nearby]):
            raise ValueError("The entered count is too large.")

        result = calculate_groundwater_potential(data)

        return jsonify({

            "status": "success",

            "application": "JalaDrishti AI",

            "location": village,

            "latitude": latitude,

            "longitude": longitude,

            "groundwater_score": result["score"],

            "potential": result["potential"],

            "shortage_risk": result["shortage_risk"],

            "recommendation": result["recommendation"],

            "disclaimer": (
                "This is an illustrative prototype estimate, "
                "not a measured groundwater level or a guarantee "
                "of borewell success. Verify with official data "
                "and a qualified hydrogeologist."
            )

        })

    except (ValueError, TypeError, OverflowError) as error:

        return jsonify({
            "status": "error",
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception("Prediction failed")

        return jsonify({
            "status": "error",
            "error": "An internal server error occurred."
        }), 500


# ---------------------------------------
# APPLICATION START
# ---------------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    # Local development only
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":

        Timer(
            2,
            lambda: webbrowser.open(
                "http://127.0.0.1:5000"
            )
        ).start()

    app.run(
        host="127.0.0.1",
        port=port,
        debug=True
    )
