// src/NewReport/AuthorSelectorModal.jsx
import React, { useState, useEffect } from "react";
import styles from "./AuthorSelectorModal.module.css";
import Button from "../Button/Button.jsx";
import { api } from "../api";

export default function AuthorSelectorModal({ selectedAuthorIds = [], onSave, onClose }) {
  const [authors, setAuthors] = useState([]);
  const [selected, setSelected] = useState(new Set(selectedAuthorIds));
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const response = await api.table.getAll("Worker");
        const data = response?.data || [];

        const mapped = data.map(w => ({
          id: w.id,
          fullName: `${w.surname} ${w.name} ${w.second_name}`.trim(),
          position: w.id_position_name,
        }));

        setAuthors(mapped);
      } catch (err) {
        console.error("Ошибка загрузки сотрудников:", err);
        setAuthors([]);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  useEffect(() => {
    setSelected(new Set(selectedAuthorIds));
  }, [selectedAuthorIds]);

  const toggle = (id) => {
    const next = new Set(selected);
    next.has(id) ? next.delete(id) : next.add(id);
    setSelected(next);
  };

  const handleSave = () => {
    const selectedList = authors.filter(a => selected.has(a.id));
    onSave(selectedList);
    onClose(); // ✅ Закрываем
  };

  const filtered = authors.filter(a =>
    a.fullName.toLowerCase().includes(search.toLowerCase()) ||
    a.position.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div className={styles.modal} onClick={e => e.stopPropagation()}>
        <h3>Выберите участников</h3>

        <div className={styles.controls}>
          <input
            type="text"
            placeholder="Поиск по ФИО или должности"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className={styles.search}
          />
          <Button onClick={onClose} content="Отмена" type="white" />
          <Button onClick={handleSave} content="Добавить" type="green" />
        </div>

        {loading ? (
          <p>Загрузка...</p>
        ) : (
          <div className={styles.list}>
            {filtered.map(author => (
              <div key={author.id} className={styles.item}>
                <label>
                  <input
                    type="checkbox"
                    checked={selected.has(author.id)}
                    onChange={() => toggle(author.id)}
                  />
                  <span>
                    {author.fullName} – {author.position}
                  </span>
                </label>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}