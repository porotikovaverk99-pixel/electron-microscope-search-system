// src/NavigationButtons/NavigationButtons.jsx
import React, { useState } from 'react';
import styles from './NavigationButtons.module.css';

function NavigationButtons({ data, onChange, button, type }) {
  const [menu, setMenu] = useState(false);

  return (
    <div className={`${styles.buttons_block} ${type ? styles[`type${type}`] : ''}`}>
      {data.map(content => (
        <button
          key={content}
          className={`${styles.button} ${button === content ? styles.active : ''}`}
          onClick={() => onChange(content)}
        >
          {content}
        </button>
      ))}

      <div className={styles.submenu}>
        <div className={`${styles.subpoints} ${menu === false ? styles.hidden : ''}`}>
          <p
            className={`${styles.subpoint} ${button === "Должности" ? styles.act : ''}`}
            onClick={() => onChange("Должности")}
          >
            Должности
          </p>
          <p
            className={`${styles.subpoint} ${button === "Темы" ? styles.act : ''}`}
            onClick={() => onChange("Темы")}
          >
            Темы
          </p>
          <p
            className={`${styles.subpoint} ${button === "Смола" ? styles.act : ''}`}
            onClick={() => onChange("Смола")}
          >
            Смола
          </p>
          <p
            className={`${styles.subpoint} ${button === "Фиксаторы" ? styles.act : ''}`}
            onClick={() => onChange("Фиксаторы")}
          >
            Фиксаторы
          </p>
        </div>
      </div>
    </div>
  );
}

export default NavigationButtons;