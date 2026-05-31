import ApiClient from './api';

const ImpositionService = {
  autoSchemes: (data) => ApiClient.post('/imposition/schemes/auto', data),
  fromSchemes: (data) => ApiClient.post('/imposition/from-schemes', data),
  auto: (data) => ApiClient.post('/imposition/auto', data),
};

export default ImpositionService;
