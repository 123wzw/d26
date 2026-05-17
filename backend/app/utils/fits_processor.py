from astropy.io import fits
import numpy as np
from datetime import datetime, timezone
import io

OBSERVATORIES = [
    'Keck Observatory',
    'Hubble Space Telescope',
    'Very Large Telescope',
    'Arecibo Observatory',
    'ALMA Observatory'
]

class FITSProcessor:
    @staticmethod
    def parse_fits_file(file_data):
        if isinstance(file_data, bytes):
            file_data = io.BytesIO(file_data)
        
        with fits.open(file_data) as hdul:
            header = hdul[0].header
            data = hdul[0].data
            
            star_name = header.get('OBJECT', 'Unknown')
            observatory = header.get('OBSERVAT', header.get('TELESCOP', 'Unknown'))
            ra = header.get('RA', 0.0)
            dec = header.get('DEC', 0.0)
            
            date_obs = header.get('DATE-OBS', None)
            if date_obs:
                try:
                    date_str = date_obs.replace('T', ' ')
                    observation_time = datetime.fromisoformat(date_str)
                    if observation_time.tzinfo is None:
                        observation_time = observation_time.replace(tzinfo=timezone.utc)
                except:
                    observation_time = datetime.now(timezone.utc)
            else:
                observation_time = datetime.now(timezone.utc)
            
            if data is not None:
                if len(data.shape) == 1:
                    spectral_intensity = data.tolist()
                elif len(data.shape) == 2:
                    spectral_intensity = data.mean(axis=0).tolist()
                else:
                    spectral_intensity = data.flatten()[:100].tolist()
            else:
                spectral_intensity = np.random.rand(100).tolist()
            
            return {
                'star_name': star_name,
                'observatory': observatory,
                'ra': float(ra) if isinstance(ra, (int, float)) else 0.0,
                'dec': float(dec) if isinstance(dec, (int, float)) else 0.0,
                'observation_time': observation_time,
                'spectral_intensity': spectral_intensity
            }
    
    @staticmethod
    def create_mock_fits(star_name=None, ra=None, dec=None, observatory=None):
        if star_name is None:
            star_names = ['Alpha Centauri', 'Betelgeuse', 'Sirius', 'Vega', 'Polaris']
            star_name = np.random.choice(star_names)
        
        if observatory is None:
            observatory = np.random.choice(OBSERVATORIES)
        
        if ra is None:
            ra = np.random.uniform(0, 360)
        if dec is None:
            dec = np.random.uniform(-90, 90)
        
        observatory_noise_factors = {
            'Keck Observatory': 0.8,
            'Hubble Space Telescope': 0.5,
            'Very Large Telescope': 0.9,
            'Arecibo Observatory': 1.2,
            'ALMA Observatory': 0.7
        }
        noise_factor = observatory_noise_factors.get(observatory, 1.0)
        
        spectral_data = (np.random.rand(100) * 1000 + np.sin(np.linspace(0, 10, 100)) * 500) * noise_factor
        
        hdu = fits.PrimaryHDU(spectral_data)
        hdu.header['OBJECT'] = star_name
        hdu.header['OBSERVAT'] = observatory
        hdu.header['TELESCOP'] = observatory
        hdu.header['RA'] = ra
        hdu.header['DEC'] = dec
        hdu.header['DATE-OBS'] = datetime.now(timezone.utc).isoformat()
        
        output = io.BytesIO()
        hdu.writeto(output)
        output.seek(0)
        
        return output.getvalue()
