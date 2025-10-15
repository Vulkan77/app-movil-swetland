# flask-backend/app.py
import os
from flask import Flask, jsonify, request
from flask_login import LoginManager
from models import User
from extensions import mysql
from flask_cors import CORS

# Importar blueprints
from login import auth_bp
from usuarios import usuarios_bp
from productos import productos_bp
from pedidos import pedidos_bp
from detalle_pedidos import detalle_pedidos_bp
from ingredientes import ingredientes_bp
from recetas import recetas_bp

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave_secreta")

# Configuración MySQL para desarrollo/producción
if os.environ.get("RAILWAY_ENVIRONMENT"):
    # Configuración para Railway (PostgreSQL)
    app.config['MYSQL_HOST'] = os.environ.get('MYSQLHOST', 'localhost')
    app.config['MYSQL_USER'] = os.environ.get('MYSQLUSER', 'root')
    app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQLPASSWORD', 'Root')
    app.config['MYSQL_DB'] = os.environ.get('MYSQLDATABASE', 'sweetland_by_anny')
    app.config['MYSQL_PORT'] = int(os.environ.get('MYSQLPORT', 3306))
else:
    # Configuración para desarrollo local
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_USER'] = 'root'
    app.config['MYSQL_PASSWORD'] = 'Root'
    app.config['MYSQL_DB'] = 'sweetland_by_anny'

mysql.init_app(app)

# CORS para React y Móvil - CONFIGURACIÓN MEJORADA
frontend_urls = [
    "http://localhost:5173", 
    "http://127.0.0.1:5173",
    "http://localhost:3000",  # Para React Native
    "exp://localhost:19000"   # Para Expo
]

CORS(app,
     origins=frontend_urls,
     supports_credentials=True,
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
     allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"],
     expose_headers=["Content-Range", "X-Content-Range"],
     max_age=600
)

# Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth_bp.login"

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Manejar OPTIONS globalmente
@app.before_request
def handle_options():
    if request.method == 'OPTIONS':
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', request.headers.get('Origin', '*'))
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
        return response

# Registrar blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(productos_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(detalle_pedidos_bp)
app.register_blueprint(ingredientes_bp)
app.register_blueprint(recetas_bp)

# ðŸš€ NUEVAS RUTAS PARA MÓVIL
@app.route("/api/mobile/recetas")
def mobile_recetas():
    """API simplificada para móvil"""
    return jsonify({
        "mensaje": "API móvil funcionando",
        "endpoints": {
            "recetas": "/api/mobile/recetas/detalle",
            "ingredientes": "/api/mobile/ingredientes",
            "productos": "/api/mobile/productos"
        }
    })

@app.route("/")
def index():
    return {"mensaje": "Backend Sweetland funcionando", "version": "mobile-ready"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)