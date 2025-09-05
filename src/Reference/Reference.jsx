// src/Reference/Reference.jsx
import React, { useState, useEffect } from "react";
import styles from "./Reference.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';

export default function Reference() {
  const [activeTable, setActiveTable] = useState(null);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Список нужных таблиц
  const allowedTables = ['Fixative', 'Position', 'Resin', 'Topic'];

  useEffect(() => {
    const loadTables = async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/api/tables");
        if (!response.ok) throw new Error('Failed to fetch tables');

        const allTables = await response.json();

        // Фильтруем, оставляем только разрешённые
        const filtered = allTables.filter(table => allowedTables.includes(table));

        setTables(filtered);

        // Устанавливаем активную таблицу (первую из подходящих)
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
      <TopPanel type={6} />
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