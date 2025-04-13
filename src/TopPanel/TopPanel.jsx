import React, { useState } from "react";
import styles from "./TopPanel.module.css";
import logo from '../images/logo.png';
import Tabs from '../Tabs/Tabs.jsx';

export default function TopPanel(props) {
  return (
      <div className={styles.top_panel}>
        <img className={styles.logo} src={logo}></img>
        <Tabs data={props.data} onChange={props.onChange} tab={props.tab}/>
        <button className={styles.enter} onClick={() => props.onChange("Авторизация")}>{props.isLoggedIn ? "Войти" : "Выйти"}</button>
    </div>
  )
}