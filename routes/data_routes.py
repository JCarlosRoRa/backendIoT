from flask import Blueprint, jsonify, request
from db import get_db_connection
from models.sensor_model import build_sensor_query 

data_bp = Blueprint('data', __name__)

@data_bp.route('/sensores', methods=['GET'])
def get_sensores():
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Parámetros opcionales del query string
        sensor = request.args.get("sensor")  # Ej: soil_ph, soil_ec, etc.
        device = request.args.get("device_id")
        fecha_inicio = request.args.get("fecha_inicio")  # Formato esperado: '2025-07-01'
        fecha_fin = request.args.get("fecha_fin")

        # Construcción dinámica de query
        query = "SELECT * FROM sensor_data WHERE TRUE"
        params = []

        if sensor:
            # Validación básica para evitar inyección SQL (solo se permite si coincide con columnas válidas)
            if sensor not in ["soil_ph", "soil_ec", "soil_moisture", "soil_temperature"]:
                return jsonify({"error": "Sensor inválido"}), 400
            query += f" AND {sensor} IS NOT NULL"

        if device:
            query += " AND device_id = %s"
            params.append(device)

        if fecha_inicio and fecha_fin:
            try:
                # Validar formato de fecha YYYY-MM-DD (opcional)
                from datetime import datetime
                datetime.strptime(fecha_inicio, "%Y-%m-%d")
                datetime.strptime(fecha_fin, "%Y-%m-%d")
            except ValueError:
                return jsonify({"error": "Formato de fecha inválido. Usa YYYY-MM-DD"}), 400

            query += " AND timestamp BETWEEN %s AND %s"
            params.extend([fecha_inicio, fecha_fin])

        cur.execute(query, tuple(params))
        rows = cur.fetchall()
        colnames = [desc[0] for desc in cur.description]

        # 🔸 Formateo del resultado final
        data = []
        for row in rows:
            row_dict = dict(zip(colnames, row))
            row_dict = {
                "device_id": row_dict.get("device_id"),
                "latitude": float(row_dict.get("latitude")),
                "longitude": float(row_dict.get("longitude")),
                "soil_ec": float(row_dict.get("soil_ec")),
                "soil_moisture": float(row_dict.get("soil_moisture")),
                "soil_ph": float(row_dict.get("soil_ph")),
                "soil_temperature": float(row_dict.get("soil_temperature")),
                "timestamp": row_dict.get("timestamp").strftime("%a, %d %b %Y %H:%M:%S GMT")
            }
            data.append(row_dict)

        return jsonify(data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cur: cur.close()
        if conn: conn.close()


@data_bp.route('/ping', methods=['GET'])
def ping():
    return jsonify({"message": "Servidor backend activo"}), 200
