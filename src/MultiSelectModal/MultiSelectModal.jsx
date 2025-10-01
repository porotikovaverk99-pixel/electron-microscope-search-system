// src/MultiSelectModal/MultiSelectModal.jsx
import React, { useState, useEffect, useRef } from "react";
import styles from "./MultiSelectModal.module.css";
import Button from "../Button/Button.jsx";
import { api } from "../api";
import Pagination from "../Pagination/Pagination.jsx";
import clean from "../images/clean.svg";
import close from "../images/close.svg";

export default function MultiSelectModal({
  isOpen,
  onClose,
  selected = [],
  title,
  onApply,
  tableName,
  type,
  singleSelect = false, // 👈 РЕЖИМ ОДИНОЧНОГО ВЫБОРА
}) {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [perPage] = useState(10);
  const [totalItems, setTotalItems] = useState(0);
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [nameField, setNameField] = useState("name");
  const [descField, setDescField] = useState("describe");
  const [surnameField, setSurnameField] = useState("surname");
  const [displayField, setDisplayField] = useState("name");
  const [headerTitle, setHeaderTitle] = useState("наименование");
  const searchTimeoutRef = useRef(null);

  // Источник истины — ref
  const allSelectedIds = useRef(new Set(selected));
  const [localSelected, setLocalSelected] = useState(new Set(selected));

  // Загрузка схемы
  useEffect(() => {
    if (!isOpen || !tableName) return;

    const loadSchema = async () => {
      try {
        const response = await fetch(`http://127.0.0.1:5000/api/tables/${tableName}/schema`);
        if (!response.ok) throw new Error('Schema load failed');
        const schema = await response.json();

        const hasName = schema.columns.some(col => col.name === 'name');
        const hasDescribe = schema.columns.some(col => col.name === 'describe');
        const hasSurname = schema.columns.some(col => col.name === 'surname');

        setNameField(hasName ? 'name' : null);
        setDescField(hasDescribe ? 'describe' : null);

        if (hasName) {
          setDisplayField('name');
          setHeaderTitle('наименование');
        } else if (hasDescribe) {
          setDisplayField('describe');
          setHeaderTitle('описание');
        }
          else if (hasSurname) {
          setDisplayField('surname');
          setHeaderTitle('фамилия');
        } else {
          setDisplayField(null);
          setHeaderTitle('значение');
        }
      } catch (err) {
        console.error("Ошибка загрузки схемы:", err);
        setDisplayField('name');
        setHeaderTitle('наименование');
      }
    };

    setPage(1);
    setSearch("");
    setItems([]);
    allSelectedIds.current = new Set(selected);
    setLocalSelected(new Set(selected));
    loadSchema();
    fetchData(1, "");
  }, [isOpen, tableName, selected]);

  // Загрузка данных
  const fetchData = async (pageNum, searchQuery = "") => {
    setLoading(true);
    const filters = [];
    if (searchQuery) {
      if (nameField) filters.push({ [nameField]: searchQuery });
      else if (descField) filters.push({ [descField]: searchQuery });
    }

    try {
      const result = await api.table.getAll(tableName, filters, pageNum, perPage, "");
      setItems(result.data || []);
      setTotalItems(result.total || 0);
    } catch (err) {
      console.error("Ошибка загрузки данных:", err);
      setItems([]);
      setTotalItems(0);
    } finally {
      setLoading(false);
    }
  };

  // Поиск с debounce
  useEffect(() => {
    if (searchTimeoutRef.current) clearTimeout(searchTimeoutRef.current);
    searchTimeoutRef.current = setTimeout(() => {
      setPage(1);
      fetchData(1, search);
    }, 700);
    return () => {
      if (searchTimeoutRef.current) clearTimeout(searchTimeoutRef.current);
    };
  }, [search]);

  // Обновление localSelected при изменении items
  useEffect(() => {
    const currentPageIds = new Set(items.map(item => item.id));
    const updated = new Set();
    currentPageIds.forEach(id => {
      if (allSelectedIds.current.has(id)) {
        updated.add(id);
      }
    });
    setLocalSelected(updated);
  }, [items]);

  // Выбрать всё / снять всё — ТОЛЬКО ДЛЯ МНОЖЕСТВЕННОГО
  const toggleAll = () => {
    if (singleSelect) return; // 👈 НЕ ДЕЛАЕМ, ЕСЛИ ОДИНОЧНЫЙ РЕЖИМ
    const currentIds = items.map(item => item.id);
    const isAllSelected = currentIds.every(id => allSelectedIds.current.has(id));

    if (isAllSelected) {
      currentIds.forEach(id => allSelectedIds.current.delete(id));
    } else {
      currentIds.forEach(id => allSelectedIds.current.add(id));
    }
    setLocalSelected(new Set(allSelectedIds.current));
  };

  // Переключение одного элемента — работает в обоих режимах
  const toggleItem = (id) => {
    if (singleSelect) {
      // 👈 РЕЖИМ ОДИНОЧНОГО ВЫБОРА: выбрали — сразу применяем и закрываем
      allSelectedIds.current.clear();
      allSelectedIds.current.add(id);
      onApply(id); // 👈 ОТПРАВЛЯЕМ ОДНО ЗНАЧЕНИЕ — ЧИСЛО!
      onClose();   // 👈 СРАЗУ ЗАКРЫВАЕМ
      return;
    }

    // 👈 РЕЖИМ МНОЖЕСТВЕННОГО: как было
    if (allSelectedIds.current.has(id)) {
      allSelectedIds.current.delete(id);
    } else {
      allSelectedIds.current.add(id);
    }
    setLocalSelected(new Set(allSelectedIds.current));
  };

  // Применить выбор — ТОЛЬКО ДЛЯ МНОЖЕСТВЕННОГО
  const handleApply = () => {
    if (singleSelect) return; // 👈 НЕ ДЕЛАЕМ, ЕСЛИ ОДИНОЧНЫЙ РЕЖИМ
    onApply(Array.from(allSelectedIds.current));
    onClose();
  };

  // Сбросить всё
  const handleClear = () => {
    allSelectedIds.current.clear();
    setLocalSelected(new Set());
    setSearch("");
    setPage(1);
    fetchData(1, "");
  };

  const goToPage = (pageNum) => {
    const newPage = Math.max(1, Math.min(pageNum, Math.ceil(totalItems / perPage)));
    if (newPage !== page) {
      setPage(newPage);
      fetchData(newPage, search);
    }
  };

  const totalPages = Math.ceil(totalItems / perPage);
  const isAllSelected = items.length > 0 && items.every(item => allSelectedIds.current.has(item.id));

  if (!isOpen) return null;

  const buttonType = type === 4 ? "blue" : type === 5 ? "green" : "yellow";

  return (
    <div className={`${styles.overlay} ${type ? styles[`modalType${type}`] : ''}`} onClick={onClose}>
      <div className={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div className={styles.header}>
          <p className={styles.header}>{title || "Выбор значений"}</p>
          <img src={close} alt="Закрыть" onClick={onClose} className={styles.closeBtn} />
        </div>

        <div className={styles.searchBlock}>
          <input
            type="text"
            placeholder="Поиск..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className={styles.searchInput}
          />
        </div>

        <div className={styles.tableContainer}>
          {loading ? (
            <div>Загрузка...</div>
          ) : items.length === 0 ? (
            <div className={styles.noResults}>Нет данных</div>
          ) : (
            <table className={styles.table}>
              <thead>
                <tr>
                  {!singleSelect && ( // 👈 ГАЛОЧКА ТОЛЬКО ПРИ МНОЖЕСТВЕННОМ
                    <th className={styles.checkboxCol}>
                      <label className={styles.checkboxLabel}>
                        <input
                          type="checkbox"
                          checked={isAllSelected}
                          onChange={toggleAll}
                          className={styles.checkbox}
                        />
                      </label>
                    </th>
                  )}
                  <th>код</th>
                  <th>{headerTitle}</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr
                    key={item.id}
                    onClick={() => toggleItem(item.id)} // 👈 КЛИК ПО СТРОКЕ — РАБОТАЕТ В ОБОИХ РЕЖИМАХ
                    className={styles.clickableRow}
                  >
                    {!singleSelect && ( // 👈 ГАЛОЧКА ТОЛЬКО ПРИ МНОЖЕСТВЕННОМ
                      <td className={styles.checkboxCol}>
                        <label className={styles.checkboxLabel}>
                          <input
                            type="checkbox"
                            checked={localSelected.has(item.id)}
                            className={styles.checkbox}
                          />
                        </label>
                      </td>
                    )}
                    <td>{item.id}</td>
                    <td>{item[displayField] ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* 👇 ПАГИНАЦИЯ — ВСЕГДА ЕСТЬ — НЕЗАВИСИМО ОТ РЕЖИМА */}
        <Pagination
          page={page}
          totalPages={totalPages}
          onPageChange={goToPage}
          disabled={loading}
        />

        {/* 👇 КНОПКА "ВЫБРАТЬ" — ТОЛЬКО ПРИ МНОЖЕСТВЕННОМ */}
        {!singleSelect && (
          <div className={styles.actions}>
            <Button onClick={handleApply} content="Выбрать" type={buttonType} />
          </div>
        )}
      </div>
    </div>
  );
}