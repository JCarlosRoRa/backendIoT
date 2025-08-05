from flask import Blueprint, jsonify, request
from db import get_db_connection

graph_bp = Blueprint('graph', __name__)

@graph_bp.route('/graficas', methods=['GET'])
def get_graph_data():
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Parámetros de filtrado
        device = request.args.get("device_id")
        variable = request.args.get("variable")  # Ej: soil_ph, soil_moisture, etc.
        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")

        # Validar variable permitida
        variables_permitidas = ["soil_ph", "soil_ec", "soil_moisture", "soil_temperature"]
        if not variable or variable not in variables_permitidas:
            return jsonify({"error": "Variable inválida o faltante"}), 400

        query = f"""
            SELECT timestamp, {variable}
            FROM sensor_data
            WHERE {variable} IS NOT NULL
        """
        params = []

        if device:
            query += " AND device_id = %s"
            params.append(device)

        if fecha_inicio and fecha_fin:
            query += " AND timestamp BETWEEN %s AND %s"
            params.extend([fecha_inicio, fecha_fin])

        query += " ORDER BY timestamp ASC"

        cur.execute(query, tuple(params))
        rows = cur.fetchall()

        # Formatear los datos como pares (x=timestamp, y=valor)
        data = []
        for row in rows:
            ts, val = row
            if val is not None:
                data.append({
                    "x": ts.strftime("%Y-%m-%d %H:%M:%S"),
                    "y": float(val)
                })

        return jsonify({
            "variable": variable,
            "data": data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if cur: cur.close()
        if conn: conn.close()
