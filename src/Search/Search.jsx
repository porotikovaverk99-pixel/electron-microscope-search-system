// src/Search/Search.jsx
import React, { useState, useEffect } from "react";
import styles from "./Search.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';

export default function Search() {
  const [activeTable, setActiveTable] = useState(null);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Список таблиц, которые нужно исключить
  const excludedTables = ['Fixative', 'Position', 'Resin', 'Topic'];

  useEffect(() => {
    const loadTables = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/tables");
        if (!response.ok) throw new Error('Failed to fetch tables');

        const allTables = await response.json();

        // Фильтруем: оставляем только те, что НЕ в списке исключённых
        const filtered = allTables.filter(table => !excludedTables.includes(table));

        setTables(filtered);

        // Устанавливаем первую таблицу из оставшихся
        if (filtered.length > 0) {
          setActiveTable(filtered[0]);
        } else {
          setActiveTable(null);
        }
      } catch (err) {
        console.error("Error loading tables:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadTables();
  }, []);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!activeTable) return <div>No tables available</div>;

  return (
    <div>
      <TopPanel type={4} />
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
          <ListForm
            key={activeTable}
            activeTable={activeTable}
            type={4}
          />
        </div>
      </div>
    </div>
  );
}