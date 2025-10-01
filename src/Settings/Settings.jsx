import React, { useState, useEffect } from "react";
import styles from "./Settings.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import Input from "../Input/Input.jsx";
import { useNavigate } from "react-router-dom"; // ← обязательно

export default function Settings({ setPage }) {
    const navigate = useNavigate(); // ← навигация

  const [excelPath, setExcelPath] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [fileStatus, setFileStatus] = useState("");

  useEffect(() => {
    fetchCurrentExcelPath();
  }, []);

  const fetchCurrentExcelPath = async () => {
    try {
      setIsLoading(true);
      setFileStatus("⏳ Загрузка пути...");

      const response = await fetch("http://localhost:5000/api/get-excel-path");

      if (response.ok) {
        const data = await response.json();
        setExcelPath(data.excel_path || "");

        // Автопроверка если путь есть
        if (data.excel_path) {
          await checkFileAccess(data.excel_path);
        } else {
          setFileStatus("⚠️ Файл не выбран");
        }
      } else {
        console.error("Ошибка при получении пути к Excel файлу");
        setFileStatus("❌ Ошибка загрузки пути");
      }
    } catch (error) {
      console.error("Ошибка сети:", error);
      setFileStatus("❌ Ошибка сети");
    } finally {
      setIsLoading(false);
    }
  };

  const checkFileAccess = async (path) => {
    try {
      setFileStatus("⏳ Проверка файла...");

      const response = await fetch("http://localhost:5000/api/check-excel-file", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ excel_path: path }),
      });

      if (response.ok) {
        const result = await response.json();

        if (result.exists && result.readable) {
          setFileStatus("✅ Файл доступен");
          return { success: true, message: "✅ Файл доступен" };
        } else if (result.exists) {
          setFileStatus("❌ Файл существует, но недоступен для чтения");
          return { success: false, message: "❌ Файл существует, но недоступен для чтения" };
        } else {
          setFileStatus("❌ Файл не существует");
          return { success: false, message: "❌ Файл не существует" };
        }
      } else {
        setFileStatus("❌ Ошибка проверки файла");
        return { success: false, message: "❌ Ошибка проверки файла" };
      }
    } catch (error) {
      setFileStatus("❌ Ошибка сети при проверке");
      console.error("Ошибка проверки файла:", error);
      return { success: false, message: "❌ Ошибка сети при проверке" };
    }
  };

  const updateExcelPathInConfig = async (newPath) => {
    try {
      setIsLoading(true);
      setFileStatus("⏳ Проверка файла...");

      // Сначала проверяем файл
      const checkResult = await checkFileAccess(newPath);

      if (!checkResult.success) {
        // Если файл недоступен, НЕ сохраняем путь и показываем ошибку
        alert(`Файл недоступен: ${checkResult.message}`);
        return false;
      }

      // Если файл доступен, сохраняем путь
      setFileStatus("⏳ Сохранение пути...");

      const response = await fetch("http://localhost:5000/api/set-excel-path", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ excel_path: newPath }),
      });

      const responseData = await response.json();

      if (response.ok) {
        setExcelPath(responseData.excel_path);
        setFileStatus("✅ Файл доступен и сохранен");
        alert("✅ Файл успешно сохранен и готов к использованию!");
        return true;
      } else {
        throw new Error(responseData.error || "Ошибка при сохранении пути");
      }
    } catch (error) {
      console.error("Ошибка:", error);
      setFileStatus("❌ Ошибка сохранения");
      alert(`Ошибка: ${error.message}`);
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const handleManualPathEdit = async () => {
    const newPath = prompt("Введите полный путь к Excel файлу:", excelPath || "C:/");
    if (newPath !== null && newPath.trim() !== "") {
      const trimmedPath = newPath.trim();

      // Проверяем расширение
      if (!trimmedPath.toLowerCase().endsWith('.xlsm') &&
          !trimmedPath.toLowerCase().endsWith('.xlsx') &&
          !trimmedPath.toLowerCase().endsWith('.xls')) {
        alert("❌ Ошибка: Файл должен иметь расширение .xlsx, .xlsm или .xls");
        return;
      }

      await updateExcelPathInConfig(trimmedPath);
    }
  };

  const debugPathInfo = async () => {
    if (!excelPath) {
      alert("⚠️ Сначала укажите путь к файлу");
      return;
    }

    try {
      setFileStatus("⏳ Диагностика...");

      const response = await fetch("http://localhost:5000/api/check-excel-file", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ excel_path: excelPath }),
      });

      if (response.ok) {
        const result = await response.json();

        let message = `ДИАГНОСТИКА ПУТИ:\n\n`;

        if (result.exists && result.readable) {
          message += `\nФайл готов к использованию!`;
          setFileStatus("✅ Файл доступен");
        } else {
          message += `\n⚠️ Файл требует внимания!`;
          setFileStatus("❌ Проблемы с файлом");
        }

        alert(message);
      } else {
        setFileStatus("❌ Ошибка диагностики");
        alert("❌ Ошибка при диагностике пути");
      }
    } catch (error) {
      setFileStatus("❌ Ошибка сети");
      alert("❌ Ошибка сети при диагностике");
    }
  };

  const testFileInMagazine = () => {
    if (!excelPath) {
      alert("⚠️ Сначала укажите путь к файлу");
      return;
    }

    // Перед переходом проверяем доступность файла
    checkFileAccess(excelPath).then(result => {
      if (result.success) {
        navigate("/magazine");
      } else {
        alert(`❌ Файл недоступен: ${result.message}\n\nПроверьте путь к файлу.`);
      }
    });
  };

  return (
    <div className={styles.pageContainer}>
      <TopPanel type={7} setPage={setPage} />

      <div className={styles.centerContainer}>
        <div className={styles.content}>
          <div className={styles.section}>
            <h2 className={styles.sectionTitle}>Настройки Excel файла</h2>

            <div className={styles.pathDisplay}>
              <Input
                header={"Текущий Excel-файл"}
                value={excelPath}
                placeholder={isLoading ? "Загрузка..." : "Путь не указан..."}
                styleType={6}
                onClick={handleManualPathEdit}
                readOnly={true}
              />
            </div>

            <div className={styles.statusSection}>
              <p className={styles.fileStatus}>
                <strong>Статус:</strong> <span className={styles.statusText}>{fileStatus}</span>
              </p>
              <p className={styles.helpText}>
                <strong>Текущий файл:</strong> {excelPath || "не указан"}
              </p>
            </div>
          </div>

          <div className={styles.section}>
            <h2 className={styles.sectionTitle}>Управление файлом</h2>
            <div className={styles.actions}>
              <button
                className={styles.actionButtonPrimary}
                onClick={handleManualPathEdit}
                disabled={isLoading}
              >
                Указать путь к файлу
              </button>
              <button
                className={styles.actionButton}
                onClick={testFileInMagazine}
                disabled={!excelPath || isLoading}
              >
                Открыть в Журнале
              </button>
            </div>
          </div>

          <div className={styles.section}>
            <h2 className={styles.sectionTitle}>Дополнительно</h2>
            <div className={styles.additionalActions}>
              <button
                className={styles.additionalButton}
                onClick={() => checkFileAccess(excelPath)}
                disabled={isLoading || !excelPath}
              >
                Проверить файл
              </button>
              <button
                className={styles.additionalButton}
                onClick={debugPathInfo}
                disabled={isLoading || !excelPath}
              >
                Диагностика
              </button>
            </div>
          </div>

          <div className={styles.infoSection}>
            <h3>Инструкция:</h3>
            <ol className={styles.infoList}>
              <li>Нажмите <strong>"Указать путь к файлу"</strong></li>
              <li>Введите полный путь к Excel файлу</li>
              <li>Система проверит доступность файла</li>
              <li>Если файл доступен - путь сохранится</li>
              <li>Нажмите <strong>"Открыть в Журнале"</strong> для работы с файлом</li>
            </ol>
            <p className={styles.note}>
              Поддерживаемые форматы: .xlsx, .xlsm, .xls
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}