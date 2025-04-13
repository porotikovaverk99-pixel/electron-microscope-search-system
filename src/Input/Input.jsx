import React from "react";
import styles from "./Input.module.css";

export default function Input({ header, value, onChange, error, errorMessage, type = "text" }) {
  return (
    <div className={styles.content_block}>
      <p className={styles.header}>{header}</p>
      <input
        className={`${styles.div_content} ${error ? styles.div_content_error : ''}`}
        type={type} // Allow specifying input type
        placeholder={"Введите " + header.toLowerCase()}
        value={value}
        onChange={onChange}
      />
      {<div className={`${styles.error} ${error ? styles.error_visible : ''}`}>{errorMessage}</div>}
    </div>
  );
}