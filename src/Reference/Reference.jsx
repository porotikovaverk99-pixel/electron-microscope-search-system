// src/Reference/Reference.jsx
import React, { useState, useEffect } from "react";
import styles from "./Reference.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';

export default function Reference({ setPage }) {
  const [activeTable, setActiveTable] = useState(null);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Список нужных таблиц — только эти
  const allowedTables = ['Fixative', 'Position', 'Resin', 'Topic'];

  // 🎯 1. Загружаем сохранённую таблицу из localStorage при первом рендере
  useEffect(() => {
    const savedTable = localStorage.getItem('activeTableReference');
    if (savedTable) {
      setActiveTable(savedTable);
    }
  }, []); // 👈 Только один раз при монтировании

  // 📡 2. Загружаем список всех таблиц из API
  useEffect(() => {
    const loadTables = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/tables");
        if (!response.ok) throw new Error('Failed to fetch tables');

        const allTables = await response.json();

        // Фильтруем: оставляем только разрешённые
        const filtered = allTables.filter(table => allowedTables.includes(table));

        setTables(filtered);
      } catch (err) {
        console.error("Error loading tables:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadTables();
  }, []); // 👈 Загружаем только один раз — без зависимости от activeTable

  // 🔁 3. После загрузки таблиц — проверяем, можно ли использовать сохранённую
  useEffect(() => {
    if (loading || error) return; // Ждём, пока данные загрузятся

    if (activeTable && !tables.includes(activeTable)) {
      // Сохранённая таблица больше не доступна — выбираем первую из разрешённых
      if (tables.length > 0) {
        setActiveTable(tables[0]);
        localStorage.setItem('activeTableReference', tables[0]);
      } else {
        setActiveTable(null);
      }
    } else if (!activeTable && tables.length > 0) {
      // Нет сохранённой таблицы — выбираем первую
      setActiveTable(tables[0]);
      localStorage.setItem('activeTableReference', tables[0]);
    }
    // Если activeTable есть и она в списке — ничего не делаем (она уже установлена)
  }, [tables, loading, error, activeTable]); // 👈 Зависимости: таблицы и статус загрузки

  // 🔄 4. Сохраняем activeTable в localStorage при каждом изменении
  useEffect(() => {
    if (activeTable) {
      localStorage.setItem('activeTableReference', activeTable);
    }
  }, [activeTable]);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!activeTable) return <div>No tables available</div>;

  return (
    <div>
      <TopPanel type={6} setPage={setPage} />
      <div className={styles.common_block}>
        <div className={styles.left_block}>
          <NavigationMenu
            data={tables}
            onChange={setActiveTable}
            activeItem={activeTable}
            type={6}
          />
        </div>

        <div className={styles.right_block}>
          <ListForm
            key={activeTable}
            activeTable={activeTable}
            type={6}
          />
        </div>
      </div>
    </div>
  );
}