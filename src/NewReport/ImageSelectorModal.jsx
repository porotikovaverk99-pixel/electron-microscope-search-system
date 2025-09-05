// src/NewReport/ImageSelectorModal.jsx
import React, { useState, useEffect } from "react";
import styles from "./ImageSelectorModal.module.css";
import Button from "../Button/Button.jsx";
import { api } from "../api";

export default function ImageSelectorModal({ selectedImageIds = [], onSave, onClose }) {
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // ✅ selected — Set из ID
  const [selected, setSelected] = useState(new Set(selectedImageIds));

  // 🔍 Фильтры
  const [searchDesc, setSearchDesc] = useState("");
  const [searchPath, setSearchPath] = useState("");
  const [dateStart, setDateStart] = useState("");
  const [dateEnd, setDateEnd] = useState("");

  // 📄 Пагинация
  const [page, setPage] = useState(1);
  const perPage = 12;
  const [total, setTotal] = useState(0);

  // ✅ Увеличение
  const [previewImg, setPreviewImg] = useState(null);

  // 🔁 Загрузка данных с дебаунсом
  useEffect(() => {
    const timer = setTimeout(() => {
      const load = async () => {
        try {
          setLoading(true);
          setError(null);

          const filters = [];
          if (searchDesc.trim()) filters.push({ describe: searchDesc.trim() });
          if (searchPath.trim()) filters.push({ path: searchPath.trim() });
          if (dateStart) filters.push({ create_date: `>=${dateStart}` });
          if (dateEnd) filters.push({ create_date: `<=${dateEnd}` });

          const response = await api.table.getAll("Images", filters, page, perPage);
          const data = response?.data || [];
          const total = response?.total || 0;

          // ✅ Только если путь есть
          const mapped = data
            .filter(img => img.path)
            .map(img => ({
              id: img.id,
              path: img.path.replace(/\\\\/g, "\\").replace(/\\/g, "/"),
              caption: img.describe || `Изображение ${img.id}`,
              date: img.create_date?.split(" ")[0] || "-",
            }));

          setImages(mapped);
          setTotal(total);
        } catch (err) {
          setError("Ошибка загрузки");
          setImages([]);
          setTotal(0);
        } finally {
          setLoading(false);
        }
      };

      load();
    }, 500);

    return () => clearTimeout(timer);
  }, [searchDesc, searchPath, dateStart, dateEnd, page]);

  // ✅ Обновляем selected при изменении selectedImageIds
  useEffect(() => {
    setSelected(new Set(selectedImageIds));
  }, [selectedImageIds]);

  // ✅ Переключение
  const toggle = (id) => {
    setSelected(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  // ✅ Увеличение
  const openPreview = (img) => {
    setPreviewImg(img);
  };

  // ✅ Сохранение — безопасно
  const handleSave = () => {
    // ✅ Если images ещё не загружены — возвращаем пустой массив
    if (!Array.isArray(images)) {
      onSave([]);
      onClose();
      return;
    }

    // ✅ Фильтруем только те, что выбраны
    const selectedImages = images.filter(img => selected.has(img.id));
    onSave(selectedImages); // ✅ Гарантированно массив
    onClose();
  };

  // ✅ Сброс страницы при изменении фильтров
  useEffect(() => {
    setPage(1);
  }, [searchDesc, searchPath, dateStart, dateEnd]);

  const startIdx = (page - 1) * perPage + 1;
  const endIdx = Math.min(startIdx + perPage - 1, total);
  const totalPages = Math.ceil(total / perPage);

  return (
    <>
      {/* Основное окно */}
      <div className={styles.overlay} onClick={onClose}>
        <div className={styles.modal} onClick={e => e.stopPropagation()}>
          <h3>Выберите изображения</h3>

          {/* Фильтры */}
          <div className={styles.controls}>
            <div className={styles.filterGroup}>
              <label>По описанию</label>
              <input
                type="text"
                placeholder="Поиск"
                value={searchDesc}
                onChange={(e) => setSearchDesc(e.target.value)}
                className={styles.search}
              />
            </div>
            <div className={styles.filterGroup}>
              <label>По пути</label>
              <input
                type="text"
                placeholder="Поиск"
                value={searchPath}
                onChange={(e) => setSearchPath(e.target.value)}
                className={styles.search}
              />
            </div>
            <div className={styles.filterGroup}>
              <label>Дата от</label>
              <input
                type="date"
                value={dateStart}
                onChange={(e) => setDateStart(e.target.value)}
                className={styles.dateInput}
              />
            </div>
            <div className={styles.filterGroup}>
              <label>Дата до</label>
              <input
                type="date"
                value={dateEnd}
                onChange={(e) => setDateEnd(e.target.value)}
                className={styles.dateInput}
              />
            </div>
          </div>

          {/* Кнопки */}
          <div className={styles.buttonGroup}>
            <Button onClick={onClose} content="Отмена" type="white" />
            <Button onClick={handleSave} content="Добавить" type="green" />
          </div>

          {/* Сетка */}
          <div className={styles.imageGrid}>
            {loading ? (
              <p>Загрузка...</p>
            ) : error ? (
              <p>{error}</p>
            ) : images.length === 0 ? (
              <p>Нет изображений</p>
            ) : (
              images.map(img => (
                <div key={img.id} className={styles.imageItem}>
                  <div className={styles.imgWrapper}>
                    <img
                      src={`http://127.0.0.1:5000/api/image?path=${encodeURIComponent(img.path)}`}
                      alt={img.caption}
                      onClick={(e) => {
                        e.stopPropagation();
                        openPreview(img);
                      }}
                      className={styles.thumbnail}
                      onError={(e) => {
                        e.target.src = "https://via.placeholder.com/150?text=Ошибка";
                        e.onerror = null;
                      }}
                    />
                  </div>
                  <div className={styles.checkboxWrapper}>
                    <div
                      className={`${styles.checkbox} ${selected.has(img.id) ? styles.checked : ""}`}
                      onClick={() => toggle(img.id)}
                    >
                      {selected.has(img.id) && "✔"}
                    </div>
                  </div>
                  <p className={styles.caption}>{img.caption}</p>
                  <p className={styles.date}>{img.date}</p>
                </div>
              ))
            )}
          </div>

          {/* Пагинация */}
          <div className={styles.pagination}>
            <span className={styles.counter}>Показано {startIdx}–{endIdx} из {total}</span>
            <div>
              <button onClick={() => setPage(1)} disabled={page === 1}>«</button>
              <button onClick={() => setPage(page - 1)} disabled={page === 1}>‹</button>
              <span>{page} из {totalPages}</span>
              <button onClick={() => setPage(page + 1)} disabled={page >= totalPages}>›</button>
              <button onClick={() => setPage(totalPages)} disabled={page >= totalPages}>»</button>
            </div>
          </div>
        </div>
      </div>

      {/* Увеличение */}
      {previewImg && (
        <div className={styles.previewOverlay} onClick={() => setPreviewImg(null)}>
          <div className={styles.previewModal} onClick={e => e.stopPropagation()}>
            <img
              src={`http://127.0.0.1:5000/api/image?path=${encodeURIComponent(previewImg.path)}`}
              alt="Увеличенное"
              className={styles.previewImage}
              onError={(e) => {
                e.target.src = "https://via.placeholder.com/800?text=Ошибка";
                e.onerror = null;
              }}
            />
            <p className={styles.previewCaption}>{previewImg.caption}</p>
          </div>
        </div>
      )}
    </>
  );
}