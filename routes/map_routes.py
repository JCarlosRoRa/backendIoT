# backend/routes/map_routes.py
from flask import Blueprint, jsonify
from db import get_db_connection

map_bp = Blueprint('map', __name__)

@map_bp.route('/mapa', methods=['GET'])
def get_map_data():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT device_id, latitude, longitude, timestamp FROM sensor_data")
        rows = cur.fetchall()
        colnames = [desc[0] for desc in cur.description]
        data = [dict(zip(colnames, row)) for row in rows]
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if cur: cur.close()
        if conn: conn.close()

