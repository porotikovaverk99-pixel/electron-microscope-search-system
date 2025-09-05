import React, { useState, useEffect } from "react";
import styles from "./Report.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';

export default function Report(props) {

  const [activeTable, setActiveTable] = useState("Report");
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadTables = async () => {
        try {
            const response = await fetch("http://127.0.0.1:5000/api/tables");
            const data = await response.json(); // Преобразуем ответ в JSON

            console.log(data);
            setTables(data || []);

            if (data && data.length > 0) {
            }
        } catch (error) {
            console.error("Error loading tables:", error);
            setError(error.message);
        } finally {
            setLoading(false);
        }
    };
    loadTables();
}, []);

  const renderTableComponent = () => {
    if (!activeTable) return null;

    switch(activeTable) {

      default: return <ListForm activeTable={activeTable}/>;
    }
  };

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;


  return (
  <div>
    <TopPanel type={5}/>
    <div className={styles.common_block}>

      <div className={styles.right_block}>
            {activeTable && <ListForm key={activeTable} activeTable={activeTable} type={5}/>}
        </div>
    </div>
    </div>
  );
}