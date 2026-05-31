import ApiClient from './api';

const MachineService = {
  getAll: () => ApiClient.get('/machines/'),
  getById: (id) => ApiClient.get(`/machines/${id}`),
  create: (data) => ApiClient.post('/machines/', data),
  update: (id, data) => ApiClient.put(`/machines/${id}`, data),
  delete: (id) => ApiClient.delete(`/machines/${id}`),
  import: (machines) => ApiClient.post('/machines/import', machines),
};

export default MachineService;
