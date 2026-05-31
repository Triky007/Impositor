import ApiClient from './api';
import API_URL from '../config';

const PdfService = {
  upload: (file) => ApiClient.uploadFile('/pdf/upload', file),
  generate: (data) => ApiClient.post('/pdf/generate', data),
  list: () => ApiClient.get('/pdf/list'),
  getDownloadUrl: (filename) => `${API_URL}/pdf/download/${filename}`,
};

export default PdfService;
