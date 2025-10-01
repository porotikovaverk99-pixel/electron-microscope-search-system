// src/StartPage/StartPage.jsx
import React, { useState } from "react";
import { useNavigate } from "react-router-dom"; // ← обязательно
import styles from "./StartPage.module.css";
import img1 from "../images/magazine.svg";
import img2 from "../images/export.svg";
import img3 from "../images/import.svg";
import img4 from "../images/search.svg";
import img5 from "../images/document.svg";
import img6 from "../images/folder.svg";
import img7 from "../images/verification.svg";
import img8 from "../images/settings.svg";
import Modal from "../Modal/Modal.jsx";

export default function StartPage() {
  const navigate = useNavigate(); // ← навигация

  const [isImportConfirmOpen, setIsImportConfirmOpen] = useState(false);
  const [isImportProgressOpen, setIsImportProgressOpen] = useState(false);
  const [importStatus, setImportStatus] = useState("");

  const [isExportConfirmOpen, setIsExportConfirmOpen] = useState(false);
  const [isExportProgressOpen, setIsExportProgressOpen] = useState(false);
  const [exportStatus, setExportStatus] = useState("");

  const [isVerificationConfirmOpen, setIsVerificationConfirmOpen] = useState(false);
  const [isVerificationProgressOpen, setIsVerificationProgressOpen] = useState(false);
  const [verificationStatus, setVerificationStatus] = useState("");

  // Функции перехода
  const goToMagazine = () => navigate("/magazine");
  const goToSearch = () => navigate("/search");
  const goToReport = () => navigate("/report");
  const goToReference = () => navigate("/reference");
  const goToSettings = () => navigate("/settings");

  // Функции импорта/экспорта/верификации — без изменений
  const handleImport = async () => {
    setIsImportConfirmOpen(false);
    setIsImportProgressOpen(true);
    setImportStatus("Загрузка данных...");

    try {
      await fetch("http://localhost:5000/api/clear-db", { method: "GET" });
      const res = await fetch("http://localhost:5000/api/import", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });

      if (res.ok) {
        setTimeout(() => {
          setImportStatus("Импорт успешно завершен");
          setTimeout(() => setIsImportProgressOpen(false), 1500);
        }, 2000);
      } else throw new Error("Ошибка");
    } catch (e) {
      setImportStatus("Ошибка при импорте");
      setTimeout(() => setIsImportProgressOpen(false), 3000);
    }
  };

  const handleExport = async () => {
    setIsExportConfirmOpen(false);
    setIsExportProgressOpen(true);
    setExportStatus("Подготовка файла...");

    try {
      const res = await fetch("http://localhost:5000/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });

      if (res.ok) {
        setTimeout(() => {
          setExportStatus("Экспорт успешно завершен");
          setTimeout(() => setIsExportProgressOpen(false), 1500);
        }, 2000);
      } else throw new Error("Ошибка");
    } catch (e) {
      setExportStatus("Ошибка при экспорте");
      setTimeout(() => setIsExportProgressOpen(false), 3000);
    }
  };

  const handleVerification = async () => {
    setIsVerificationConfirmOpen(false);
    setIsVerificationProgressOpen(true);
    setVerificationStatus("Проверка данных...");

    try {
      const res = await fetch("http://localhost:5000/api/verification", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });

      if (res.ok) {
        setTimeout(() => {
          setVerificationStatus("Верификация завершена");
          setTimeout(() => setIsVerificationProgressOpen(false), 1500);
        }, 2000);
      } else throw new Error("Ошибка");
    } catch (e) {
      setVerificationStatus("Ошибка при верификации");
      setTimeout(() => setIsVerificationProgressOpen(false), 3000);
    }
  };

  return (
    <div className={styles.block}>
      <div className={styles.content}>
        <div className={styles.header}>
          <h1 className={styles.title}>Информационно-поисковая система</h1>
          <p className={styles.subtitle}>Централизованная система управления данными</p>
        </div>

        <div className={styles.grid}>
          <button className={styles.card} onClick={goToMagazine}>
            <div className={styles.cardIcon}><img src={img1} alt="Журнал" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Журнал</h3>
              <p className={styles.cardDescription}>Просмотр и управление записями</p>
            </div>
          </button>

          <button className={styles.card} onClick={() => setIsExportConfirmOpen(true)}>
            <div className={styles.cardIcon}><img src={img2} alt="Экспорт" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Экспорт</h3>
              <p className={styles.cardDescription}>Выгрузка данных в файл</p>
            </div>
          </button>

          <button className={styles.card} onClick={() => setIsImportConfirmOpen(true)}>
            <div className={styles.cardIcon}><img src={img3} alt="Импорт" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Импорт</h3>
              <p className={styles.cardDescription}>Загрузка данных из файла</p>
            </div>
          </button>

          <button className={styles.card} onClick={() => setIsVerificationConfirmOpen(true)}>
            <div className={styles.cardIcon}><img src={img7} alt="Верификация" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Верификация</h3>
              <p className={styles.cardDescription}>Проверка целостности данных</p>
            </div>
          </button>

          <button className={styles.card} onClick={goToSearch}>
            <div className={styles.cardIcon}><img src={img4} alt="Поиск данных" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Поиск данных</h3>
              <p className={styles.cardDescription}>Расширенный поиск по системе</p>
            </div>
          </button>

          <button className={styles.card} onClick={goToReport}>
            <div className={styles.cardIcon}><img src={img5} alt="Отчеты" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Отчеты</h3>
              <p className={styles.cardDescription}>Генерация аналитических отчетов</p>
            </div>
          </button>

          <button className={styles.card} onClick={goToReference}>
            <div className={styles.cardIcon}><img src={img6} alt="Справочники" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Справочники</h3>
              <p className={styles.cardDescription}>Управление справочной информацией</p>
            </div>
          </button>

          <button className={styles.card} onClick={goToSettings}>
            <div className={styles.cardIcon}><img src={img8} alt="Настройки" /></div>
            <div className={styles.cardContent}>
              <h3 className={styles.cardTitle}>Настройки</h3>
              <p className={styles.cardDescription}>Настройки системы и интерфейса</p>
            </div>
          </button>
        </div>
      </div>

      {/* Модалки */}
      <Modal isOpen={isImportConfirmOpen} onClose={() => setIsImportConfirmOpen(false)} closable>
        <div className={styles.modalContent}>
          <h3 className={styles.modalTitle}>Подтверждение импорта</h3>
          <p className={styles.modalDescription}>Вы уверены, что хотите запустить импорт данных?</p>
          <div className={styles.modalActions}>
            <button onClick={() => setIsImportConfirmOpen(false)} className={styles.modalSecondary}>Отмена</button>
            <button onClick={handleImport} className={styles.modalPrimary}>Начать импорт</button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={isImportProgressOpen} closable={false}>
        <div className={styles.modalContent}>
          <div className={styles.spinner}></div>
          <h3 className={styles.modalTitle}>Импорт данных</h3>
          <p className={styles.modalStatus}>{importStatus}</p>
        </div>
      </Modal>

      <Modal isOpen={isExportConfirmOpen} onClose={() => setIsExportConfirmOpen(false)} closable>
        <div className={styles.modalContent}>
          <h3 className={styles.modalTitle}>Подтверждение экспорта</h3>
          <p className={styles.modalDescription}>Вы уверены, что хотите запустить экспорт данных?</p>
          <div className={styles.modalActions}>
            <button onClick={() => setIsExportConfirmOpen(false)} className={styles.modalSecondary}>Отмена</button>
            <button onClick={handleExport} className={styles.modalPrimary}>Начать экспорт</button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={isExportProgressOpen} closable={false}>
        <div className={styles.modalContent}>
          <div className={styles.spinner}></div>
          <h3 className={styles.modalTitle}>Экспорт данных</h3>
          <p className={styles.modalStatus}>{exportStatus}</p>
        </div>
      </Modal>

      <Modal isOpen={isVerificationConfirmOpen} onClose={() => setIsVerificationConfirmOpen(false)} closable>
        <div className={styles.modalContent}>
          <h3 className={styles.modalTitle}>Подтверждение верификации</h3>
          <p className={styles.modalDescription}>Вы уверены, что хотите запустить верификацию данных?</p>
          <div className={styles.modalActions}>
            <button onClick={() => setIsVerificationConfirmOpen(false)} className={styles.modalSecondary}>Отмена</button>
            <button onClick={handleVerification} className={styles.modalPrimary}>Начать проверку</button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={isVerificationProgressOpen} closable={false}>
        <div className={styles.modalContent}>
          <div className={styles.spinner}></div>
          <h3 className={styles.modalTitle}>Верификация данных</h3>
          <p className={styles.modalStatus}>{verificationStatus}</p>
        </div>
      </Modal>
    </div>
  );
}