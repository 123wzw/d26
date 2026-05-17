from flask import Blueprint, request, jsonify
from datetime import datetime
from app import db, socketio
from app.models.observation import Observation, OBSERVATORIES
from app.services.minio_service import minio_service
from app.utils.fits_processor import FITSProcessor

bp = Blueprint('api', __name__)

@bp.route('/observations', methods=['POST'])
def upload_observation():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        file_data = file.read()
        
        fits_data = FITSProcessor.parse_fits_file(file_data)
        
        object_name, file_size = minio_service.upload_fits_file(file_data)
        
        observation = Observation(
            star_name=fits_data['star_name'],
            observatory=fits_data['observatory'],
            ra=fits_data['ra'],
            dec=fits_data['dec'],
            observation_time=fits_data['observation_time'],
            spectral_intensity=fits_data['spectral_intensity'],
            minio_object_name=object_name,
            file_size=file_size
        )
        
        db.session.add(observation)
        db.session.commit()
        
        socketio.emit('new_observation', observation.to_dict())
        
        return jsonify(observation.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/observations', methods=['GET'])
def get_observations():
    start_time = request.args.get('start_time')
    end_time = request.args.get('end_time')
    star_name = request.args.get('star_name')
    observatory = request.args.get('observatory')
    observatories = request.args.getlist('observatories')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 100))
    
    query = Observation.query
    
    if start_time:
        query = query.filter(Observation.observation_time >= datetime.fromisoformat(start_time))
    if end_time:
        query = query.filter(Observation.observation_time <= datetime.fromisoformat(end_time))
    if star_name:
        query = query.filter(Observation.star_name.ilike(f'%{star_name}%'))
    if observatory:
        query = query.filter(Observation.observatory == observatory)
    if observatories:
        query = query.filter(Observation.observatory.in_(observatories))
    
    query = query.order_by(Observation.observation_time.desc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'observations': [obs.to_dict() for obs in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@bp.route('/observations/compare', methods=['GET'])
def get_comparison_data():
    star_name = request.args.get('star_name', 'Alpha Centauri')
    observatories = request.args.getlist('observatories')
    
    if not observatories:
        observatories = OBSERVATORIES[:3]
    
    result = {}
    for obs_name in observatories:
        observations = Observation.query.filter_by(
            star_name=star_name,
            observatory=obs_name
        ).order_by(Observation.observation_time.desc()).limit(20).all()
        
        result[obs_name] = [obs.to_dict() for obs in observations]
    
    return jsonify(result)

@bp.route('/observations/<int:observation_id>', methods=['GET'])
def get_observation(observation_id):
    observation = Observation.query.get_or_404(observation_id)
    return jsonify(observation.to_dict())

@bp.route('/observations/generate-mock', methods=['POST'])
def generate_mock_observation():
    try:
        data = request.get_json() or {}
        star_name = data.get('star_name')
        observatory = data.get('observatory')
        
        fits_data = FITSProcessor.create_mock_fits(
            star_name=star_name,
            observatory=observatory
        )
        
        parsed_data = FITSProcessor.parse_fits_file(fits_data)
        
        object_name, file_size = minio_service.upload_fits_file(fits_data)
        
        observation = Observation(
            star_name=parsed_data['star_name'],
            observatory=parsed_data['observatory'],
            ra=parsed_data['ra'],
            dec=parsed_data['dec'],
            observation_time=parsed_data['observation_time'],
            spectral_intensity=parsed_data['spectral_intensity'],
            minio_object_name=object_name,
            file_size=file_size
        )
        
        db.session.add(observation)
        db.session.commit()
        
        socketio.emit('new_observation', observation.to_dict())
        
        return jsonify(observation.to_dict()), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/observations/generate-mock-batch', methods=['POST'])
def generate_mock_batch():
    try:
        data = request.get_json() or {}
        star_name = data.get('star_name', 'Alpha Centauri')
        count = int(data.get('count', 5))
        
        created = []
        for i in range(count):
            for obs_name in OBSERVATORIES[:3]:
                fits_data = FITSProcessor.create_mock_fits(
                    star_name=star_name,
                    observatory=obs_name
                )
                
                parsed_data = FITSProcessor.parse_fits_file(fits_data)
                
                object_name, file_size = minio_service.upload_fits_file(fits_data)
                
                observation = Observation(
                    star_name=parsed_data['star_name'],
                    observatory=parsed_data['observatory'],
                    ra=parsed_data['ra'],
                    dec=parsed_data['dec'],
                    observation_time=parsed_data['observation_time'],
                    spectral_intensity=parsed_data['spectral_intensity'],
                    minio_object_name=object_name,
                    file_size=file_size
                )
                
                db.session.add(observation)
                created.append(observation.to_dict())
        
        db.session.commit()
        
        return jsonify({
            'message': f'Created {len(created)} observations',
            'observations': created
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/stars', methods=['GET'])
def get_stars():
    stars = db.session.query(
        Observation.star_name,
        db.func.count(Observation.id).label('observation_count')
    ).group_by(Observation.star_name).all()
    
    return jsonify([{
        'star_name': star.star_name,
        'observation_count': star.observation_count
    } for star in stars])

@bp.route('/observatories', methods=['GET'])
def get_observatories():
    observatory_counts = db.session.query(
        Observation.observatory,
        db.func.count(Observation.id).label('observation_count')
    ).group_by(Observation.observatory).all()
    
    result = []
    for obs in OBSERVATORIES:
        count = next((c.observation_count for c in observatory_counts if c.observatory == obs), 0)
        result.append({
            'name': obs,
            'observation_count': count
        })
    
    for obs_count in observatory_counts:
        if obs_count.observatory not in OBSERVATORIES:
            result.append({
                'name': obs_count.observatory,
                'observation_count': obs_count.observation_count
            })
    
    return jsonify(result)

@bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()})
