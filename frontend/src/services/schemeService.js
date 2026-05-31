import ApiClient from './api';

const SchemeService = {
  getAll: () => ApiClient.get('/schemes/'),
  getById: (id) => ApiClient.get(`/schemes/${id}`),
  create: (data) => ApiClient.post('/schemes/', data),
  update: (id, data) => ApiClient.put(`/schemes/${id}`, data),
  delete: (id) => ApiClient.delete(`/schemes/${id}`),
  validate: (data) => ApiClient.post('/schemes/validate', data),
  import: (schemes) => ApiClient.post('/schemes/import', schemes),
};

export default SchemeService;
