import React, { useState } from "react";
import styles from "./NavigationMenu.module.css";
import NavigationButtons from '../NavigationButtons/NavigationButtons.jsx';
import Calendar from '../Calendar/Calendar.jsx';

export default function NavigationMenu(props) {
  return (

      <div className={styles.common_block}>
          <div className={styles.calendar}>
            <Calendar/>
          </div>
        <NavigationButtons data={props.data} onChange={props.onChange} button={props.button}/>
    </div>
  )
}