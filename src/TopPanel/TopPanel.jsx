import React, { useState } from "react";
import styles from "./TopPanel.module.css";
import img1 from '../images/magazine.svg';
import img4 from '../images/search.svg';
import img5 from '../images/document.svg';
import img6 from '../images/folder.svg';
import img7 from '../images/return.svg';
import img8 from '../images/settings.svg';
import Tabs from '../Tabs/Tabs.jsx';
import { useNavigate } from "react-router-dom"; // ← обязательно

export default function TopPanel(props) {
    const navigate = useNavigate(); // ← навигация

  return (
      <div className={`${styles.top_panel} ${styles["top_panel" + props.type]}`}>
          {props.type == 1 && <>
        <img className={styles.logo} src={img1}></img>
        <p className={styles.text}>Журнал</p>
        </>
        }
          {props.type == 4 && <>
        <img className={styles.logo} src={img4}></img>
        <p className={styles.text}>Поиск данных</p>
        </>
        }
    {props.type == 5 && <>
        <img className={styles.logo} src={img5}></img>
        <p className={styles.text}>Отчеты</p>
        </>
        }
    {props.type == 6 && <>
        <img className={styles.logo} src={img6}></img>
        <p className={styles.text}>Справочники</p>
        </>
        }
    {props.type == 7 && <>
        <img className={styles.logo} src={img8}></img>
        <p className={styles.text}>Настройки</p>
        </>
        }
    <button onClick={() => (navigate("/"))} className={styles.open_close_btn}>
            {"Назад"}
          </button>
    </div>
  )
}