import ApiClient from './api';

const PaperService = {
  getAll: () => ApiClient.get('/papers/'),
  getById: (id) => ApiClient.get(`/papers/${id}`),
  create: (data) => ApiClient.post('/papers/', data),
  update: (id, data) => ApiClient.put(`/papers/${id}`, data),
  delete: (id) => ApiClient.delete(`/papers/${id}`),
  import: (papers) => ApiClient.post('/papers/import', papers),
};

export default PaperService;
