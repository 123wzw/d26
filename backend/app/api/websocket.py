connected_clients = set()

def register_socketio_handlers(socketio):
    
    @socketio.on('connect')
    def handle_connect():
        connected_clients.add(request.sid)
        print(f'Client connected: {request.sid}')
    
    @socketio.on('disconnect')
    def handle_disconnect():
        connected_clients.discard(request.sid)
        print(f'Client disconnected: {request.sid}')
    
    @socketio.on('request_recent_data')
    def handle_request_recent_data():
        from app.models.observation import Observation
        recent_observations = Observation.query.order_by(
            Observation.observation_time.desc()
        ).limit(10).all()
        
        for obs in recent_observations:
            socketio.emit('new_observation', obs.to_dict(), room=request.sid)

from flask import request
