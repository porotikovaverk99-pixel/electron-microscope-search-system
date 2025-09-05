// src/NewReport/PreviewModal.jsx
import React from "react";
import styles from "./PreviewModal.module.css";
import Button from "../Button/Button.jsx";

export default function PreviewModal({ report, onClose, onDownload }) {
  const formattedDate = new Date(report.date).toLocaleDateString("ru-RU", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  }).replace(" г.", "");

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modal} onClick={e => e.stopPropagation()}>
        <div className={styles.doc}>
          <h1 className={styles.title}>{report.title}</h1>

          <p className={styles.label}>Методы исследования: <span>{report.methods}</span></p>
          <p className={styles.label}>Цель: <span>{report.goal}</span></p>
          <p className={styles.label}>Результаты: <span>{report.results}</span></p>

          {Array.isArray(report.sections) && report.sections.length > 0 ? (
            report.sections.map((section, idx) => (
              <div key={idx} className={styles.section}>
                <h3 className={styles.sectionTitle}>{idx + 1}. {section.title}</h3>

                <div className={styles.imageGroup}>
                  {Array.isArray(section.images) && section.images.length > 0 ? (
                    section.images.map((img, imgIdx) => (
                      <div key={imgIdx} className={styles.imageWrapper}>
                        <img
                          src={`http://127.0.0.1:5000/api/image?path=${encodeURIComponent(img.path)}`}
                          alt={img.caption}
                          className={styles.image}
                          onError={(e) => {
                            e.target.src = "https://via.placeholder.com/600x400?text=Ошибка+загрузки";
                          }}
                        />
                        <p className={styles.caption}>Рис. {idx + 1}.{imgIdx + 1} — {img.caption}</p>
                      </div>
                    ))
                  ) : null}
                </div>

                {section.conclusion && (
                  <p className={styles.label}>Заключение: <span>{section.conclusion}</span></p>
                )}
              </div>
            ))
          ) : null}

          <p className={styles.boldText}>Исследование выполнено в лаборатории индикации и ультраструктурного анализа микроорганизмов НИЦЭМ им. Н.Ф. Гамалеи.</p>
          <p className={styles.boldText}>В работе принимали участие:</p>

          <ol className={styles.participants}>
            {Array.isArray(report.authors) && report.authors.length > 0 ? (
              report.authors.map((a) => (
                <li key={a.id} className={styles.boldText}>
                  {a.fullName} – {a.degree ? a.degree + ', ' : ''}{a.position}
                </li>
              ))
            ) : (
              <li className={styles.boldText}>Участники не указаны</li>
            )}
          </ol>

          <div className={styles.signature}>
            <p className={styles.boldText}>Заведующий лабораторией индикации и ультраструктурного анализа микроорганизмов</p>
            <p className={styles.boldText}>В. Г. Жуховицкий</p>
            <p className={styles.boldText}>{formattedDate} года</p>
          </div>
        </div>

        <div className={styles.actions}>
          <Button onClick={onClose} content="Закрыть" type="white" />
          <Button onClick={onDownload} content="Скачать Word" type="green" />
        </div>
      </div>
    </div>
  );
}