from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy
from config import Config
from app.services.minio_service import minio_service

db = SQLAlchemy()
socketio = SocketIO()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    CORS(app, origins=config_class.CORS_ORIGINS)
    
    db.init_app(app)
    minio_service.init_app(app)
    
    socketio.init_app(
        app,
        cors_allowed_origins=config_class.SOCKETIO_CORS_ALLOWED_ORIGINS,
        async_mode='eventlet'
    )
    
    from app.api.routes import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    from app.api.websocket import register_socketio_handlers
    register_socketio_handlers(socketio)
    
    return app
