// src/NewReport/NewReport.jsx
import React, { useState } from "react";
import styles from "./NewReport.module.css";
import TopPanel from "../TopPanel/TopPanel.jsx";
import Input from "../Input/Input.jsx";
import Button from "../Button/Button.jsx";
import ImageSelectorModal from "./ImageSelectorModal.jsx";
import AuthorSelectorModal from "./AuthorSelectorModal.jsx";
import PreviewModal from "./PreviewModal.jsx";
import { generateDocx } from "./generateDocx";

export default function NewReport() {
  const [report, setReport] = useState({
    title: "",
    date: new Date().toISOString().split("T")[0],
    methods: "",
    goal: "",
    results: "",
    sections: [
      {
        id: 1,
        title: "",
        images: [],
        conclusion: "",
      },
    ],
    authors: [],
  });

  const [isImageModalOpen, setIsImageModalOpen] = useState(false);
  const [isAuthorModalOpen, setIsAuthorModalOpen] = useState(false);
  const [isPreviewOpen, setIsPreviewOpen] = useState(false);
  const [activeSectionId, setActiveSectionId] = useState(null);

  const updateReport = (field, value) => {
    setReport((prev) => ({ ...prev, [field]: value }));
  };

  const addSection = () => {
    const newId = Date.now();
    setReport((prev) => ({
      ...prev,
      sections: [
        ...prev.sections,
        {
          id: newId,
          title: "",
          images: [],
          conclusion: "",
        },
      ],
    }));
  };

  const removeSection = (id) => {
    if (report.sections.length <= 1) {
      alert("Нельзя удалить единственный раздел");
      return;
    }
    setReport((prev) => ({
      ...prev,
      sections: prev.sections.filter((s) => s.id !== id),
    }));
  };

  const updateSection = (id, field, value) => {
    setReport((prev) => ({
      ...prev,
      sections: prev.sections.map((s) =>
        s.id === id ? { ...s, [field]: value } : s
      ),
    }));
  };

  const openImageModal = (sectionId) => {
    setActiveSectionId(sectionId);
    setIsImageModalOpen(true);
  };

  const openPreview = () => {
    if (!report.title.trim()) {
      alert("Введите название отчёта");
      return;
    }
    setIsPreviewOpen(true);
  };

  return (
    <div className={styles.page}>

      <div className={styles.form_block}>
        <p className={styles.header}>Формирование отчёта</p>

        <div className={styles.inputs}>
          <Input
            type="text"
            header="Наименование отчёта"
            value={report.title}
            onChange={(e) => updateReport("title", e.target.value)}
          />
          <Input
            type="date"
            header="Дата формирования"
            value={report.date}
            onChange={(e) => updateReport("date", e.target.value)}
          />
          <Input
            type="text"
            header="Методы исследования"
            value={report.methods}
            onChange={(e) => updateReport("methods", e.target.value)}
          />
          <Input
            type="text"
            header="Цель"
            value={report.goal}
            onChange={(e) => updateReport("goal", e.target.value)}
          />
          <Input
            type="textarea"
            header="Результаты"
            value={report.results}
            onChange={(e) => updateReport("results", e.target.value)}
            placeholder="Введите результаты..."
          />

          <div className={styles.btn_row}>
            <Button
              onClick={() => setIsAuthorModalOpen(true)}
              content="Редактировать участников"
              type="green"
            />
          </div>

          {report.authors.length > 0 && <p>Участников: {report.authors.length}</p>}
        </div>

        {/* Разделы */}
        <div className={styles.sections}>
          {report.sections.map((section) => (
            <div key={section.id} className={styles.section}>
              <div className={styles.sectionHeader}>
                <p className={styles.sectionHeader}>Раздел</p>
                <Button
                  onClick={() => removeSection(section.id)}
                  content="×"
                  type="red"
                  size="small"
                />
              </div>

              <Input
                type="text"
                header="Заголовок раздела"
                value={section.title}
                onChange={(e) => updateSection(section.id, "title", e.target.value)}
                placeholder="Введите заголовок..."
              />

              <div className={styles.imageContainer}>
                <label>Изображения</label>
                <div
                  className={styles.imageGrid}
                  onClick={() => openImageModal(section.id)}
                >
                  {section.images.length === 0 ? (
                    <div className={styles.addImagePlaceholder}>
                      <span>+</span>
                      <p>Добавить изображения</p>
                    </div>
                  ) : (
                    section.images.map((img) => (
                      <div key={img.id} className={styles.imageItem}>
                        <img
                          src={`http://127.0.0.1:5000/api/image?path=${encodeURIComponent(
                            img.path
                          )}`}
                          alt={img.caption}
                          onError={(e) => {
                            e.target.src = "https://via.placeholder.com/100?text=Ошибка";
                          }}
                        />
                      </div>
                    ))
                  )}
                </div>
              </div>

              <Input
                type="textarea"
                header="Заключение раздела"
                value={section.conclusion}
                onChange={(e) => updateSection(section.id, "conclusion", e.target.value)}
                placeholder="Введите заключение..."
              />
            </div>
          ))}
        </div>

        <div className={styles.addSection}>
          <button className={styles.addSectionBtn} onClick={addSection}>{"+ Добавить раздел"}</button>
        </div>

        <div className={styles.actions}>
          <Button onClick={openPreview} content="Предпросмотр" type="white" />
          <Button onClick={() => generateDocx(report)} content="Скачать Word" type="green" />
        </div>
      </div>

      {/* Модальные окна */}
      {isImageModalOpen && (
        <ImageSelectorModal
          selectedImageIds={
            report.sections.find((s) => s.id === activeSectionId)?.images.map((i) => i.id) || []
          }
          onSave={(selectedImages) => {
            updateSection(activeSectionId, "images", selectedImages);
            setIsImageModalOpen(false);
            setActiveSectionId(null);
          }}
          onClose={() => {
            setIsImageModalOpen(false);
            setActiveSectionId(null);
          }}
        />
      )}

      {isAuthorModalOpen && (
        <AuthorSelectorModal
          selectedAuthorIds={report.authors.map((a) => a.id)}
          onSave={(selectedAuthors) => {
            updateReport("authors", selectedAuthors);
            setIsAuthorModalOpen(false);
          }}
          onClose={() => setIsAuthorModalOpen(false)}
        />
      )}

      {isPreviewOpen && (
        <PreviewModal
          report={report}
          onClose={() => setIsPreviewOpen(false)}
          onDownload={() => generateDocx(report)}
        />
      )}
    </div>
  );
}