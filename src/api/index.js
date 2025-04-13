const BASE_URL = 'http://localhost:5000/api';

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
    throw new Error(`API request failed: ${response.status}`);
  }

  return response.json();
}


export const api = {

  getHelloMessage: () => request('/hello'),

  employees: {
    getAll: () => request('/employees'),
    getById: (id) => request(`/employees/${id}`),
    create: (employeeData) => request('/employees', 'POST', employeeData),
    update: (id, employeeData) => request(`/employees/${id}`, 'PUT', employeeData),
    delete: (id) => request(`/employees/${id}`, 'DELETE'),
    search: (query) => request(`/employees/search?q=${query}`),
  },

  users: {
    getAll: () => request('/users'),
    getById: (id) => request(`/users/${id}`),
    create: (userData) => request('/users', 'POST', userData),
    update: (id, userData) => request(`/users/${id}`, 'PUT', userData),
    delete: (id) => request(`/users/${id}`, 'DELETE'),
  },

};