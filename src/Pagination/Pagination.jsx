// src/Pagination/Pagination.jsx
import React from "react";
import styles from "./Pagination.module.css";
import left from "../images/left.svg";
import leftActive from "../images/leftActive.svg";
import right from "../images/right.svg";
import rightActive from "../images/rightActive.svg";

export default function Pagination({ page, totalPages, onPageChange, disabled = false }) {
  const handlePrev = () => {
    if (page > 1 && !disabled) {
      onPageChange(page - 1);
    }
  };

  const handleNext = () => {
    if (page < totalPages && !disabled) {
      onPageChange(page + 1);
    }
  };

  return (
    <div className={styles.pagination}>
      <button
        onClick={handlePrev}
        disabled={page === 1 || disabled}
        className={styles.arrowButton}
        aria-label="Предыдущая страница"
      >
        <img
          src={page === 1 || disabled ? left : leftActive}
          alt="Предыдущая"
          className={styles.arrowIcon}
        />
      </button>

      <span className={styles.pageInfo}>
        Страница {page} из {totalPages || 1}
      </span>

      <button
        onClick={handleNext}
        disabled={page === totalPages || disabled}
        className={styles.arrowButton}
        aria-label="Следующая страница"
      >
        <img
          src={page === totalPages || disabled ? right : rightActive}
          alt="Следующая"
          className={styles.arrowIcon}
        />
      </button>
    </div>
  );
}