// src/NewReport/ImageSelectorModal.jsx
import React, { useState, useEffect } from "react";
import styles from "./ImageSelectorModal.module.css";
import Button from "../Button/Button.jsx";
import Input from "../Input/Input.jsx";
import Header from "../Header/Header.jsx";
import Pagination from "../Pagination/Pagination.jsx";
import { api } from "../api";

export default function ImageSelectorModal({ selectedImageIds = [], onSave, onClose }) {
  const [images, setImages] = useState([]); // Текущая страница
  const [allImages, setAllImages] = useState({}); // ВСЕ изображения (обновляются при каждом открытии)
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // ✅ ИНИЦИАЛИЗИРУЕМ selected при открытии — НО НЕ ПЕРЕЗАПИСЫВАЕМ ПОТОМ
  const [selected, setSelected] = useState(() => new Set(selectedImageIds));

  // 🔍 Фильтры — теперь через Input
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
  const openPreview = (img) => {
    setPreviewImg(img);
  };

  // 🔁 ЗАГРУЖАЕМ ВСЕ ИЗОБРАЖЕНИЯ ПРИ КАЖДОМ ОТКРЫТИИ МОДАЛКИ — АКТУАЛЬНЫЕ
  useEffect(() => {
    const loadAllImages = async () => {
      try {
        setLoading(true);
        setError(null);

        // 👇 ЗАГРУЖАЕМ ВСЕ ИЗОБРАЖЕНИЯ — ОДИН РАЗ ПРИ ОТКРЫТИИ МОДАЛКИ
        // Фильтры НЕ ПРИМЕНЯЮТСЯ ПРИ ПЕРВОМ ЗАПРОСЕ — чтобы получить ВСЁ
        const response = await api.table.getAll("Metadata", [], 1, 1000000);
        const data = response?.data || [];
        const total = data.length;

        // ✅ Создаём словарь всех изображений — СВЕЖИЙ
        const allMapped = data
          .filter(img => img.name)
          .map(img => ({
            id: img.id,
            name: img.name.replace(/\\\\/g, "\\").replace(/\\/g, "/"),
            date: img.create_date?.split(" ")[0] || "-",
          }));

        setAllImages(
          allMapped.reduce((acc, img) => ({ ...acc, [img.id]: img }), {})
        );
        setTotal(total);

        // 👇 ПРИМЕНЯЕМ ФИЛЬТРЫ — чтобы отобразить отфильтрованный список
        const filtered = allMapped.filter(img => {
          if (searchDesc && !img.caption.toLowerCase().includes(searchDesc.toLowerCase())) return false;
          if (searchPath && !img.name.toLowerCase().includes(searchPath.toLowerCase())) return false;
          if (dateStart && img.date < dateStart) return false;
          if (dateEnd && img.date > dateEnd) return false;
          return true;
        });

        // 👇 ОТСОБРАТЬ ТЕКУЩУЮ СТРАНИЦУ
        const startIndex = (page - 1) * perPage;
        const endIndex = startIndex + perPage;
        const currentPageImages = filtered.slice(startIndex, endIndex);

        setImages(currentPageImages);


      } catch (err) {
        console.error("Ошибка загрузки всех изображений:", err);
        setError("Ошибка загрузки изображений");
        setAllImages({});
        setImages([]);
        setTotal(0);
      } finally {
        setLoading(false);
      }
    };

    // 👈 ЗАПУСКАЕМ ЗАГРУЗКУ КАЖДЫЙ РАЗ, КОГДА МОДАЛКА ОТКРЫВАЕТСЯ
    loadAllImages();
  }, [searchDesc, searchPath, dateStart, dateEnd, page]); // 👈 ЗАВИСИМОСТЬ ОТ ФИЛЬТРОВ И СТРАНИЦЫ — ВСЁ ПРАВИЛЬНО

  // ✅ ОБНОВЛЕНИЕ ТЕКУЩЕЙ СТРАНИЦЫ — ПРИ СМЕНЕ СТРАНИЦЫ
  useEffect(() => {
    if (Object.keys(allImages).length === 0) return;

    // Применяем фильтры к полному списку
    const allImagesArray = Object.values(allImages);
    const filtered = allImagesArray.filter(img => {
      if (searchDesc && !img.caption.toLowerCase().includes(searchDesc.toLowerCase())) return false;
      if (searchPath && !img.name.toLowerCase().includes(searchPath.toLowerCase())) return false;
      if (dateStart && img.date < dateStart) return false;
      if (dateEnd && img.date > dateEnd) return false;
      return true;
    });

    const startIndex = (page - 1) * perPage;
    const endIndex = startIndex + perPage;
    const currentPageImages = filtered.slice(startIndex, endIndex);

    setImages(currentPageImages);
  }, [page, searchDesc, searchPath, dateStart, dateEnd, allImages]);

  // ✅ СБРОС СТРАНИЦЫ ПРИ ИЗМЕНЕНИИ ФИЛЬТРОВ
  useEffect(() => {
    setPage(1);
  }, [searchDesc, searchPath, dateStart, dateEnd]);

  // ✅ Переключение галочек
  const toggle = (id) => {
    setSelected(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  // ✅ Сохранение — берёт данные из свежего allImages
  const handleSave = () => {
    const selectedIds = Array.from(selected);
    const selectedImages = selectedIds.map(id => allImages[id]).filter(Boolean);

    if (selectedImages.length === 0) {
      onClose();
      return;
    }

    onSave(selectedImages);
    onClose();
  };

  // ✅ ОЧИСТИТЬ ВСЕ ВЫБРАННЫЕ — НЕ ЗАКРЫВАЕМ МОДАЛКУ!
  const handleClear = () => {
    setSelected(new Set());
  };

  const startIdx = (page - 1) * perPage + 1;
  const endIdx = Math.min(startIdx + perPage - 1, total);
  const totalPages = Math.ceil(total / perPage);

  return (
    <>
      {/* Основное окно */}
      <div className={styles.overlay} onClick={onClose}>
        <div className={styles.modal} onClick={e => e.stopPropagation()}>
          <Header>Выберите изображения</Header>

          {/* Фильтры — теперь через Input */}
          <div className={styles.controls}>
            <Input
              type="text"
              header="По пути"
              value={searchPath}
              onChange={(e) => setSearchPath(e.target.value)}
              placeholder="Введите путь"
              styleType={4}
            />
            <Input
              type="date"
              header="Дата от"
              value={dateStart}
              onChange={(e) => setDateStart(e.target.value)}
              styleType={4}
            />
            <Input
              type="date"
              header="Дата до"
              value={dateEnd}
              onChange={(e) => setDateEnd(e.target.value)}
              styleType={4}
            />
          </div>

          {/* Сетка — отображаем только текущую страницу */}
          <div className={styles.imageGrid}>
            {loading ? (
              <p>Загрузка...</p>
            ) : error ? (
              <p>{error}</p>
            ) : total === 0 ? (
              <p>Нет изображений</p>
            ) : (
              images.map(img => (
                <div key={img.id} className={styles.imageItem}>
                  <div className={styles.imgWrapper}>
                    <img
                      src={`http://127.0.0.1:5000/api/image?name=${encodeURIComponent(img.name)}`}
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
                  <p className={styles.date}>{img.create_date}</p>
                </div>
              ))
            )}
          </div>

          {/* ПАГИНАЦИЯ — работает на отфильтрованном total */}
          <Pagination
            page={page}
            totalPages={totalPages}
            onPageChange={setPage}
            disabled={loading}
          />

          {/* Индикатор выбранного */}
          <div className={styles.selectedCount}>
            Выбрано: {selected.size} из {total}
          </div>

          {/* Кнопки */}
          <div className={styles.buttonGroup}>
            <Button onClick={handleClear} content="Очистить" type="white" />
            <Button onClick={handleSave} content="Добавить" type="green" />
          </div>
        </div>
      </div>

      {/* Увеличение — как было у вас */}
      {previewImg && (
        <div className={styles.previewOverlay} onClick={() => setPreviewImg(null)}>
          <div className={styles.previewModal} onClick={e => e.stopPropagation()}>
            <img
              src={`http://127.0.0.1:5000/api/image?name=${encodeURIComponent(previewImg.name)}`}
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