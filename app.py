from flask import Flask
from flask_cors import CORS

from routes.data_routes import data_bp
from routes.export_routes import export_bp
from routes.map_routes import map_bp
from routes.ndvi_routes import ndvi_bp
from routes.data_graph import graph_bp


app = Flask(__name__)
CORS(app)  # Habilita CORS para comunicación con React

# Registrar los blueprints
app.register_blueprint(data_bp)
app.register_blueprint(export_bp)
app.register_blueprint(map_bp)  
app.register_blueprint(ndvi_bp)
app.register_blueprint(graph_bp)

@app.route('/')
def home():
    return "Backend para monitoreo de sensores activo"

if __name__ == '__main__':
    app.run(debug=True, port=5000)
