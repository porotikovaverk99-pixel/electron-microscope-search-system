// src/Input/Input.jsx
import React from "react";
import styles from "./Input.module.css";

export default function Input({
  header,
  value,
  onChange,
  error,
  errorVisible, // 👈 НОВЫЙ ПРОП — ВСЕГДА true, чтобы блок не прыгал
  errorMessage,
  type = "text",
  long = false,
  placeholder,
  onClick,
  readOnly,
  className,
  styleType // ✅ Принимаем новый проп
}) {
  const defaultPlaceholder = placeholder || (readOnly ? "Выберите..." : "Введите " + (header?.toLowerCase() || ""));

  return (
    <div className={styles.content_block}>
      {header && <p className={styles.header}>{header}</p>}
      <input
        className={`
          ${long ? styles.div_content_long : styles.div_content}
          ${error ? styles.div_content_error : ''}
          ${styleType ? styles[`type${styleType}`] : ''}
          ${className || ''}
        `}
        type={type}
        placeholder={defaultPlaceholder}
        value={value}
        onChange={readOnly ? undefined : onChange}
        onClick={onClick}
        readOnly={readOnly}
      />
      {/* 👇 БЛОК ОШИБКИ — ВСЕГДА СУЩЕСТВУЕТ, НО ВИДИМ ТОЛЬКО ПРИ ОШИБКЕ */}
      <div
        className={`${styles.error} ${errorVisible ? styles.error_visible : ''}`}
        style={{ minHeight: '0px' }} // 👈 ФИКСИРОВАННАЯ ВЫСОТА — НЕТ ПРЫЖКОВ!
      >
        {errorMessage}
      </div>
    </div>
  );
}