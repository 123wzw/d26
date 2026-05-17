from minio import Minio
from minio.error import S3Error
from flask import current_app
import io
import uuid

class MinIOService:
    def __init__(self, app=None):
        self.client = None
        self.bucket_name = None
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        self.client = Minio(
            app.config['MINIO_ENDPOINT'],
            access_key=app.config['MINIO_ACCESS_KEY'],
            secret_key=app.config['MINIO_SECRET_KEY'],
            secure=app.config['MINIO_SECURE']
        )
        self.bucket_name = app.config['MINIO_BUCKET']
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        if not self.client.bucket_exists(self.bucket_name):
            self.client.make_bucket(self.bucket_name)
    
    def upload_fits_file(self, file_data, filename=None):
        if filename is None:
            filename = f"observation_{uuid.uuid4()}.fits"
        
        if isinstance(file_data, bytes):
            file_data = io.BytesIO(file_data)
        
        file_data.seek(0, io.SEEK_END)
        file_size = file_data.tell()
        file_data.seek(0)
        
        self.client.put_object(
            self.bucket_name,
            filename,
            file_data,
            file_size,
            content_type='application/fits'
        )
        
        return filename, file_size
    
    def get_fits_file(self, object_name):
        try:
            response = self.client.get_object(self.bucket_name, object_name)
            return io.BytesIO(response.read())
        except S3Error:
            return None
    
    def delete_fits_file(self, object_name):
        try:
            self.client.remove_object(self.bucket_name, object_name)
            return True
        except S3Error:
            return False

minio_service = MinIOService()
