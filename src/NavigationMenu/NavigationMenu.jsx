// src/NavigationMenu/NavigationMenu.jsx
import React from "react";
import styles from "./NavigationMenu.module.css";
import NavigationButtons from '../NavigationButtons/NavigationButtons.jsx';

export default function NavigationMenu({ data, onChange, activeItem, type }) {
  return (
    <div className={`${styles.common_block} ${styles[`type${type}`]}`}>
      <NavigationButtons
        data={data}
        onChange={onChange}
        button={activeItem}
        type={type}
      />
    </div>
  );
}