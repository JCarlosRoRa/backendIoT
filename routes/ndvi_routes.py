# backend/routes/ndvi_routes.py
from flask import Blueprint, jsonify
import os

ndvi_bp = Blueprint('ndvi', __name__)

@ndvi_bp.route('/ndvi', methods=['GET'])
def get_ndvi_images():
    # Simula rutas a archivos de NDVI
    ndvi_dir = os.getenv("NDVI_FOLDER", "./ndvi_data")
    if not os.path.exists(ndvi_dir):
        return jsonify([])

    archivos = [f for f in os.listdir(ndvi_dir) if f.endswith(".tif")]
    return jsonify(archivos)
