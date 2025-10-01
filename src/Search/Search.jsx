// src/Search/Search.jsx
import React, { useState, useEffect } from "react";
import styles from "./Search.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';

export default function Search({ setPage }) {
  const [activeTable, setActiveTable] = useState(null);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const excludedTables = ['Fixative', 'Position', 'Resin', 'Topic', 'TableComments'];

  // 🎯 1. Загружаем сохранённую таблицу при первом рендере
  useEffect(() => {
    const savedTable = localStorage.getItem('activeTable');
    if (savedTable) {
      setActiveTable(savedTable);
    }
  }, []); // Только один раз при монтировании

  // 📡 2. Загружаем список всех таблиц (один раз)
  useEffect(() => {
    const loadTables = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/tables");
        if (!response.ok) throw new Error('Failed to fetch tables');

        const allTables = await response.json();
        const filtered = allTables.filter(table => !excludedTables.includes(table));

        setTables(filtered);
      } catch (err) {
        console.error("Error loading tables:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadTables();
  }, []); // Загружаем один раз

  // 🔁 3. После загрузки таблиц — проверяем, валидна ли сохранённая таблица
  useEffect(() => {
    if (loading || error) return;

    if (activeTable && tables.includes(activeTable)) {
      // Таблица валидна — ничего не делаем
      return;
    }

    // Если активная таблица не установлена или недоступна — выбираем первую
    if (tables.length > 0) {
      const newActive = tables[0];
      setActiveTable(newActive);
      localStorage.setItem('activeTable', newActive);
    } else {
      setActiveTable(null);
    }
  }, [tables, loading, error, activeTable]);

  // 🔄 4. Сохраняем activeTable в localStorage при изменении
  useEffect(() => {
    if (activeTable) {
      localStorage.setItem('activeTable', activeTable);
    }
  }, [activeTable]);

  if (loading) return <div className={styles.loading}>Загрузка...</div>;
  if (error) return <div className={styles.error}>Ошибка: {error}</div>;
  if (tables.length === 0) return <div className={styles.empty}>Нет доступных таблиц</div>;

  return (
    <div>
      <TopPanel type={4} setPage={setPage} />
      <div className={styles.common_block}>
        <div className={styles.left_block}>
          <NavigationMenu
            data={tables}
            onChange={setActiveTable}
            activeItem={activeTable}
            type={4}
          />
        </div>

        <div className={styles.right_block}>
          {/* 🔥 Рендерим ListForm ТОЛЬКО если activeTable — непустая строка */}
          {typeof activeTable === 'string' && activeTable.trim() !== '' && (
            <ListForm
              key={activeTable}
              activeTable={activeTable}
              type={4}
            />
          )}
        </div>
      </div>
    </div>
  );
}