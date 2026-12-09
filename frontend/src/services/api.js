import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export const apiService = {
  /**
   * Predict rice disease using multimodal inputs (image and/or text).
   * @param {Object} options
   * @param {File} [options.image] - The image file object
   * @param {string} [options.text] - Symptom description
   * @param {string} [options.strategy='auto'] - Late fusion strategy: 'auto', 'weighted', 'gated', or 'average'
   * @param {number} [options.topK=9] - Number of top results
   */
  async predict({ image, text, strategy = 'auto', topK = 9 }) {
    if (image) {
      const formData = new FormData();
      formData.append('image', image);
      if (text && text.trim()) {
        formData.append('text', text.trim());
      }
      formData.append('strategy', strategy);
      formData.append('top_k', topK.toString());

      const response = await apiClient.post('/predict', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      return response.data;
    } else {
      // Text only: send clean JSON payload
      const response = await apiClient.post('/predict', {
        text: text ? text.trim() : '',
        strategy,
        top_k: topK,
      }, {
        headers: {
          'Content-Type': 'application/json',
        },
      });
      return response.data;
    }
  },

  /**
   * Get supported disease classes and agronomic information.
   */
  async getClasses() {
    const response = await apiClient.get('/classes');
    return response.data;
  },

  /**
   * Fetch list of rice diseases from the backend database.
   * @param {Object} [options]
   * @param {boolean} [options.homeOnly=false] - Only diseases displayed on the Home page
   */
  async getDiseases({ homeOnly = false } = {}) {
    const response = await apiClient.get('/diseases', {
      params: homeOnly ? { home_only: true } : {},
    });
    return response.data;
  },

  /**
   * Fetch a single rice disease by slug or model class key from the backend database.
   * @param {string} slug
   */
  async getDiseaseBySlug(slug) {
    const response = await apiClient.get(`/diseases/${encodeURIComponent(slug)}`);
    return response.data;
  },

  /**
   * Check system health and model loading status.
   */
  async getHealth() {
    const response = await apiClient.get('/health');
    return response.data;
  },
};

export default apiService;
