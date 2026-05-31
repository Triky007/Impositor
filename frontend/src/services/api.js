/**
 * API client genérico para Impositor.
 */
import API_URL from '../config';

class ApiClient {
  static async request(endpoint, options = {}) {
    const url = `${API_URL}${endpoint}`;
    const config = {
      headers: { 'Content-Type': 'application/json', ...options.headers },
      ...options,
    };

    const response = await fetch(url, config);

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `Error ${response.status}`);
    }

    return response.json();
  }

  static get(endpoint) {
    return this.request(endpoint);
  }

  static post(endpoint, data) {
    return this.request(endpoint, { method: 'POST', body: JSON.stringify(data) });
  }

  static put(endpoint, data) {
    return this.request(endpoint, { method: 'PUT', body: JSON.stringify(data) });
  }

  static delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  }

  static async uploadFile(endpoint, file) {
    const url = `${API_URL}${endpoint}`;
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(url, { method: 'POST', body: formData });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(error.detail || `Error ${response.status}`);
    }

    return response.json();
  }
}

export default ApiClient;
