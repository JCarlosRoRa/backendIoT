# backend/models/sensor_model.py
def build_sensor_query(sensor=None, device=None, start=None, end=None):
    query = "SELECT * FROM sensor_data WHERE TRUE"
    params = []

    if sensor:
        query += f" AND {sensor} IS NOT NULL"

    if device:
        query += " AND device_id = %s"
        params.append(device)

    if start and end:
        query += " AND timestamp BETWEEN %s AND %s"
        params.extend([start, end])

    return query, params
