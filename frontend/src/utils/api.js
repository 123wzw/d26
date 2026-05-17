import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

export const observationApi = {
  getObservations: (params) => api.get('/observations', { params }),
  getObservation: (id) => api.get(`/observations/${id}`),
  uploadObservation: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/observations', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  generateMock: (data) => api.post('/observations/generate-mock', data),
  generateMockBatch: (data) => api.post('/observations/generate-mock-batch', data),
  getComparisonData: (params) => api.get('/observations/compare', { params }),
  getStars: () => api.get('/stars'),
  getObservatories: () => api.get('/observatories')
}

export default api
