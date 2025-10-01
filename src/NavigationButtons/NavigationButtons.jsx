// src/NavigationButtons/NavigationButtons.jsx
import React, { useState } from 'react';
import styles from './NavigationButtons.module.css';
import { tableNamesMap } from '../utils/tableNamesMap'; // 👈 ИМПОРТИРУЕМ МАППИНГ

function NavigationButtons({ data, onChange, button, type }) {
  const [menu, setMenu] = useState(false);

  return (
    <div className={`${styles.buttons_block} ${type ? styles[`type${type}`] : ''}`}>
      {/* Основные кнопки — отображаем русские названия */}
      {data.map(content => (
        <button
          key={content}
          className={`${styles.button} ${button === content ? styles.active : ''}`}
          onClick={() => onChange(content)} // 👈 ПЕРЕДАЁМ АНГЛИЙСКОЕ ИМЯ — НЕ ИЗМЕНЯЕМ!
        >
          {tableNamesMap[content] || content} {/* 👈 ВЫВОДИМ ПЕРЕВОД, ЕСЛИ ЕСТЬ */}
        </button>
      ))}

      {/* Подменю — тоже используем переводы */}
      <div className={styles.submenu}>
        <div className={`${styles.subpoints} ${menu === false ? styles.hidden : ''}`}>
          <p
            className={`${styles.subpoint} ${button === "Должности" ? styles.act : ''}`}
            onClick={() => onChange("Position")} // 👈 ПЕРЕДАЁМ АНГЛИЙСКОЕ ИМЯ!
          >
            Должности
          </p>
          <p
            className={`${styles.subpoint} ${button === "Темы" ? styles.act : ''}`}
            onClick={() => onChange("Topic")} // 👈 ПЕРЕДАЁМ АНГЛИЙСКОЕ ИМЯ!
          >
            Темы
          </p>
          <p
            className={`${styles.subpoint} ${button === "Смола" ? styles.act : ''}`}
            onClick={() => onChange("Resin")} // 👈 ПЕРЕДАЁМ АНГЛИЙСКОЕ ИМЯ!
          >
            Смола
          </p>
          <p
            className={`${styles.subpoint} ${button === "Фиксаторы" ? styles.act : ''}`}
            onClick={() => onChange("Fixative")} // 👈 ПЕРЕДАЁМ АНГЛИЙСКОЕ ИМЯ!
          >
            Фиксаторы
          </p>
        </div>
      </div>
    </div>
  );
}

export default NavigationButtons;