from flask import Flask, jsonify

app = Flask(__name__)

data = {
    "STA_01": {"station_name": "Berlin Mitte", "latitude": 52.52, "longitude": 13.405},
    "STA_02": {"station_name": "Paris Center", "latitude": 48.8566, "longitude": 2.3522},
}

@app.route("/stations/<station_code>")
def get_station(station_code):
    if station_code in data:
        return jsonify({
            "station_code": station_code,
            **data[station_code]
        })
    return {"error": "Not found"}, 404

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)