from datetime import datetime, timezone
from app import db

OBSERVATORIES = [
    'Keck Observatory',
    'Hubble Space Telescope',
    'Very Large Telescope',
    'Arecibo Observatory',
    'ALMA Observatory'
]

class Observation(db.Model):
    __tablename__ = 'observations'
    
    id = db.Column(db.Integer, primary_key=True)
    star_name = db.Column(db.String(100), nullable=False, index=True)
    observatory = db.Column(db.String(100), nullable=False, index=True)
    ra = db.Column(db.Float, nullable=False)
    dec = db.Column(db.Float, nullable=False)
    observation_time = db.Column(db.DateTime, nullable=False, index=True)
    spectral_intensity = db.Column(db.JSON, nullable=False)
    minio_object_name = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.BigInteger)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        def ensure_utc_timezone(dt):
            if dt is None:
                return None
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.isoformat()
        
        return {
            'id': self.id,
            'star_name': self.star_name,
            'observatory': self.observatory,
            'ra': self.ra,
            'dec': self.dec,
            'observation_time': ensure_utc_timezone(self.observation_time),
            'spectral_intensity': self.spectral_intensity,
            'minio_object_name': self.minio_object_name,
            'file_size': self.file_size,
            'created_at': ensure_utc_timezone(self.created_at)
        }
