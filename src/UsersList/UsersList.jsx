import React, { useState, useEffect } from 'react';

function Employees() {
  const [employees, setEmployees] = useState([]);
  const [form, setForm] = useState({
    lastName: '',
    firstName: '',
    middleName: '',
    position: ''
  });

  useEffect(() => {
    fetch('/api/employees')
      .then(res => res.json())
      .then(data => setEmployees(data));
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();
    fetch('/api/employees', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form)
    })
    .then(() => {
      // Обновляем список после добавления
      return fetch('/api/employees');
    })
    .then(res => res.json())
    .then(data => setEmployees(data));
  };

  return (
    <div>
      <h2>Сотрудники</h2>
      <form onSubmit={handleSubmit}>
        <input
          placeholder="Фамилия"
          value={form.lastName}
          onChange={(e) => setForm({...form, lastName: e.target.value})}
          required
        />
        {/* Аналогичные инпуты для других полей */}
        <button type="submit">Добавить</button>
      </form>

      <ul>
        {employees.map(emp => (
          <li key={emp.id}>
            {emp.last_name} {emp.first_name} - {emp.position}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default Employees;