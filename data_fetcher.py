import os
from datetime import datetime
from decimal import Decimal
import boto3
import psycopg2
from dotenv import load_dotenv

from config import DB_CONFIG

# Cargar variables de entorno
load_dotenv()

registros_insertados = 0
registros_fallidos = 0


def get_dynamodb_table(table_name: str):
    """Inicializa conexión a DynamoDB y devuelve la tabla especificada."""
    dynamodb = boto3.resource(
        'dynamodb',
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("AWS_DEFAULT_REGION")
    )
    return dynamodb.Table(table_name)


def get_postgres_connection():
    """Retorna una conexión PostgreSQL usando DB_CONFIG."""
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        port=DB_CONFIG["port"]
    )


def safe_float(value):
    """Convierte valores decimales o no numéricos a float seguro."""
    if isinstance(value, Decimal):
        return float(value)
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def sync_dynamodb_to_postgres():
    global registros_insertados, registros_fallidos

    try:
        table = get_dynamodb_table("SensorData")
        response = table.scan()
        data = response['Items']
        print(f"[INFO] Se obtuvieron {len(data)} registros desde DynamoDB")

    except Exception as e:
        print("[ERROR] Error al leer DynamoDB:", e)
        return

    try:
        conn = get_postgres_connection()
        cur = conn.cursor()
        print("[INFO] Conexión a PostgreSQL exitosa")
    except Exception as e:
        print("[ERROR] Error al conectar a PostgreSQL:", e)
        return

    for item in data:
        try:
            device_id = item.get('device_id', '')
            ts_raw = item.get('timestamp')

            # Conversión de fecha
            timestamp = (
                datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
                if isinstance(ts_raw, str)
                else ts_raw
            )

            latitude = safe_float(item.get('latitude'))
            longitude = safe_float(item.get('longitude'))
            soil_moisture = safe_float(item.get('soil_moisture'))
            soil_temperature = safe_float(item.get('soil_temperature'))
            soil_ec = safe_float(item.get('soil_ec'))
            soil_ph = safe_float(item.get('soil_ph'))

            cur.execute("""
                INSERT INTO sensor_data (
                    device_id, timestamp, latitude, longitude,
                    soil_moisture, soil_temperature, soil_ec, soil_ph
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (device_id, timestamp) DO NOTHING;
            """, (
                device_id, timestamp, latitude, longitude,
                soil_moisture, soil_temperature, soil_ec, soil_ph
            ))

            registros_insertados += 1

        except Exception as e:
            print(f"[WARN] Error insertando el dato {item}: {e}")
            conn.rollback()
            registros_fallidos += 1

    try:
        conn.commit()
        print(f"[SUCCESS] Registros insertados: {registros_insertados}")
        print(f"[FAIL] Registros con error: {registros_fallidos}")
    except Exception as e:
        print("[ERROR] Error al hacer commit:", e)

    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    sync_dynamodb_to_postgres()
