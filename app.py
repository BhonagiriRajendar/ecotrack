# ============================================
# EcoTrack Garbage Monitoring System — Flask Backend
# ============================================

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from datetime import datetime
import mysql.connector

app = Flask(__name__)
CORS(app)

# ── MySQL Configuration ─────────────────────
DB_CONFIG = {
    "host": "turntable.proxy.rlwy.net",
    "user": "root",
    "password": "wigeiceyGBCjmgrSrkGlCmwUNAILaudU",        # ← Set your MySQL root password here
    "database": "railway",
    "port":20756
}


def get_db():
    """Create and return a new database connection."""
    return mysql.connector.connect(**DB_CONFIG)


# ── Routes ───────────────────────────────────

@app.route("/")
def dashboard():
    """Serve the main dashboard page."""
    return render_template("index.html")


@app.route("/alert", methods=["POST"])
def receive_alert():
    """
    POST /alert
    Receives JSON from the ESP32 simulation and upserts the bin record.
    Expected payload: { binId, fillLevel, status, lat, lng }
    """
    data = request.get_json(force=True)

    bin_id     = data.get("binId")
    fill_level = data.get("fillLevel", 0)
    status     = data.get("status", "OK")
    lat        = data.get("lat", 0.0)
    lng        = data.get("lng", 0.0)

    if not bin_id:
        return jsonify({"error": "binId is required"}), 400

    now = datetime.now()
    last_seen = now.strftime("%Y-%m-%d %H:%M:%S")

    # Determine the filled_at value
    if status == "Full":
        filled_at = now.strftime("%Y-%m-%d %H:%M:%S")
    else:
        filled_at = "Cleared"

    conn = get_db()
    cursor = conn.cursor()

    try:
        # UPSERT: Insert or update on duplicate key
        sql = """
            INSERT INTO bins (bin_id, fill_level, status, latitude, longitude, filled_at, last_seen)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                fill_level = VALUES(fill_level),
                status     = VALUES(status),
                latitude   = VALUES(latitude),
                longitude  = VALUES(longitude),
                filled_at  = VALUES(filled_at),
                last_seen  = VALUES(last_seen)
        """
        cursor.execute(sql, (bin_id, fill_level, status, lat, lng, filled_at, last_seen))
        conn.commit()
        return jsonify({"message": "OK", "binId": bin_id, "status": status}), 200

    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500

    finally:
        cursor.close()
        conn.close()


@app.route("/api/bins", methods=["GET"])
def get_bins():
    """
    GET /api/bins
    Returns every bin record as a JSON array for the frontend dashboard.
    """
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM bins ORDER BY bin_id ASC")
        rows = cursor.fetchall()

        # Serialise datetime objects to strings
        for row in rows:
            if isinstance(row.get("last_seen"), datetime):
                row["last_seen"] = row["last_seen"].strftime("%Y-%m-%d %H:%M:%S")
            if isinstance(row.get("filled_at"), datetime):
                row["filled_at"] = row["filled_at"].strftime("%Y-%m-%d %H:%M:%S")

        return jsonify(rows), 200

    except mysql.connector.Error as err:
        return jsonify({"error": str(err)}), 500

    finally:
        cursor.close()
        conn.close()


# ── Entry Point ──────────────────────────────
if __name__ == "__main__":
    print("╔══════════════════════════════════════════════╗")
    print("║   EcoTrack Garbage Monitoring — Flask API    ║")
    print("║   http://127.0.0.1:5000                      ║")
    print("╚══════════════════════════════════════════════╝")
    app.run(host="0.0.0.0", port=5000, debug=True)
