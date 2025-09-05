// src/api.js
const BASE_URL = 'http://127.0.0.1:5000/api';

async function request(endpoint, method = 'GET', data = null) {
  const options = {
    method,
    headers: {
      'Content-Type': 'application/json',
    },
  };

  if (data) {
    options.body = JSON.stringify(data);
  }

  const response = await fetch(`${BASE_URL}${endpoint}`, options);

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`API request failed: ${response.status} ${errorText}`);
  }

  return response.json();
}

export const api = {

  getHelloMessage: () => request('/hello'),

  employees: {
    getAll: (page = 1, perPage = 20) => request(`/employees?page=${page}&per_page=${perPage}`),
    getById: (id) => request(`/employees/${id}`),
    create: (employeeData) => request('/employees', 'POST', employeeData),
    update: (id, employeeData) => request(`/employees/${id}`, 'PUT', employeeData),
    delete: (id) => request(`/employees/${id}`, 'DELETE'),
    search: (query, page = 1, perPage = 20) =>
      request(`/employees/search?q=${query}&page=${page}&per_page=${perPage}`),
  },

  tables: {
    getAll: () => request('/tables'),
  },

  table: {
    // ✅ Используем POST для сложных фильтров
    getAll: async (tableName = "", filters = [], page = 1, perPage = 20, searchQuery = '') => {
      return request('/tables/search', 'POST', {
        table: tableName,
        filters,
        page,
        per_page: perPage,
        search: searchQuery
      });
    },
  },

  posts: {
    getAll: (page = 1, perPage = 20) => request(`/posts?page=${page}&per_page=${perPage}`),
    getById: (id) => request(`/posts/${id}`),
    create: (postData) => request('/posts', 'POST', postData),
    update: (id, postData) => request(`/posts/${id}`, 'PUT', postData),
    delete: (id) => request(`/posts/${id}`, 'DELETE'),
    search: (query, page = 1, perPage = 20) =>
      request(`/posts/search?q=${query}&page=${page}&per_page=${perPage}`),
  },

  themes: {
    getAll: (page = 1, perPage = 20) => request(`/themes?page=${page}&per_page=${perPage}`),
    getById: (id) => request(`/themes/${id}`),
    create: (themeData) => request('/themes', 'POST', themeData),
    update: (id, themeData) => request(`/themes/${id}`, 'PUT', themeData),
    delete: (id) => request(`/themes/${id}`, 'DELETE'),
    search: (query, page = 1, perPage = 20) =>
      request(`/themes/search?q=${query}&page=${page}&per_page=${perPage}`),
  },

  resins: {
    getAll: (page = 1, perPage = 20) => request(`/resins?page=${page}&per_page=${perPage}`),
    create: (resinData) => request('/resins', 'POST', resinData),
    delete: (id) => request(`/resins/${id}`, 'DELETE'),
  },

  laboratories: {
    getAll: (page = 1, perPage = 20) => request(`/laboratories?page=${page}&per_page=${perPage}`),
    create: (labData) => request('/laboratories', 'POST', labData),
    delete: (id) => request(`/laboratories/${id}`, 'DELETE'),
  },

  retainers: {
    getAll: (page = 1, perPage = 20) => request(`/retainers?page=${page}&per_page=${perPage}`),
    create: (retainerData) => request('/retainers', 'POST', retainerData),
    delete: (id) => request(`/retainers/${id}`, 'DELETE'),
  },

  blocks: {
    getAll: (page = 1, perPage = 20) => request(`/blocks?page=${page}&per_page=${perPage}`),
    create: (blockData) => request('/blocks', 'POST', blockData),
    delete: (id) => request(`/blocks/${id}`, 'DELETE'),
  },

  pictures: {
    getAll: (page = 1, perPage = 20) => request(`/pictures?page=${page}&per_page=${perPage}`),
    getById: (id) => request(`/pictures/${id}`),
  },

  reports: {
    getAll: (page = 1, perPage = 20) => request(`/reports?page=${page}&per_page=${perPage}`)
  },

  users: {
    getAll: () => request('/users'),
    getById: (id) => request(`/users/${id}`),
    create: (userData) => request('/users', 'POST', userData),
    update: (id, userData) => request(`/users/${id}`, 'PUT', userData),
    delete: (id) => request(`/users/${id}`, 'DELETE'),
  },
};