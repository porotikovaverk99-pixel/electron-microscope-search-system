// src/CustomDatePicker/CustomDatePicker.jsx
import React from "react";
import DatePicker from "react-datepicker";
import "react-datepicker/dist/react-datepicker.css";
import styles from "./CustomDatePicker.module.css";

export default function CustomDatePicker({ selected, onChange, label, placeholder = "Выберите дату" }) {
  return (
    <div className={styles.datePickerWrapper}>
      {label && <label className={styles.label}>{label}</label>}
      <DatePicker
        selected={selected}
        onChange={onChange}
        dateFormat="dd.MM.yyyy"
        placeholderText={placeholder}
        className={styles.dateInput}
        popperClassName={styles.popper}
        calendarClassName={styles.calendar}
        showPopperArrow={false}
        portalId="root-portal"
      />
    </div>
  );
}