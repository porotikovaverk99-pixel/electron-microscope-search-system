import React from "react";
import styles from "./StartPage.module.css";

// Импортируем иконки
import img1 from "../images/magazine.svg";
import img2 from "../images/export.svg";
import img3 from "../images/import.svg";
import img4 from "../images/search.svg";
import img5 from "../images/document.svg";
import img6 from "../images/folder.svg";

export default function StartPage({ setPage }) {
  return (
    <div className={styles.block}>
      <div className={styles.content}>
        {/* Первая строка кнопок */}
        <div className={styles.btns}>
          <button className={styles.btn1} onClick={() => setPage("magazine")}>
            <img src={img1} alt="Журнал" />
            <span>Журнал</span>
          </button>
          <button className={styles.btn2}>
            <img src={img2} alt="Экспорт" />
            <span>Экспорт</span>
          </button>
          <button className={styles.btn3}>
            <img src={img3} alt="Импорт" />
            <span>Импорт</span>
          </button>
        </div>

        {/* Вторая строка кнопок */}
        <div className={styles.btns}>
          <button className={styles.btn4} onClick={() => setPage("search")}>
            <img src={img4} alt="Поиск данных" />
            <span>Поиск данных</span>
          </button>
          <button className={styles.btn5} onClick={() => setPage("report")}>
            <img src={img5} alt="Отчеты" />
            <span>Отчеты</span>
          </button>
          <button className={styles.btn6} onClick={() => setPage("reference")}>
            <img src={img6} alt="Справочники" />
            <span>Справочники</span>
          </button>
        </div>
      </div>
    </div>
  );
}