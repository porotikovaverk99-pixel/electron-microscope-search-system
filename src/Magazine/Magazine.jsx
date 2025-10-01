// src/Magazine/Magazine.jsx
import React, { useState, useEffect, useRef } from "react";
import styles from "./Magazine.module.css";
import TopPanel from "../TopPanel/TopPanel.jsx";
import Header from '../Header/Header.jsx';
import * as XLSX from "xlsx";

export default function Magazine({ setPage }) {
  const [workbook, setWorkbook] = useState(null);
  const [sheetNames, setSheetNames] = useState([]);
  const [activeSheet, setActiveSheet] = useState("");
  const [data, setData] = useState([]);
  const [excelPath, setExcelPath] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [colWidths, setColWidths] = useState({});

  // Получение текущего пути к Excel
  useEffect(() => {
    fetchCurrentExcelPath();
  }, []);

  const fetchCurrentExcelPath = async () => {
    try {
      const response = await fetch("http://localhost:5000/api/get-excel-path");
      if (response.ok) {
        const data = await response.json();
        setExcelPath(data.excel_path || "");
      }
    } catch (error) {
      console.error("Ошибка при получении пути:", error);
    }
  };

  // Загрузка Excel-файла
  useEffect(() => {
    if (!excelPath) return;

    const loadExcelFile = async () => {
      try {
        setIsLoading(true);
        const response = await fetch("http://localhost:5000/api/load-excel", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ excel_path: excelPath }),
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const arrayBuffer = await response.arrayBuffer();

        const wb = XLSX.read(arrayBuffer, {
          type: "array",
          bookVBA: true,
          cellNF: true,
        });

        const names = wb.SheetNames;
        setWorkbook(wb);
        setSheetNames(names);
        setActiveSheet(names[0]);
      } catch (err) {
        console.error("Ошибка загрузки Excel:", err);
        alert("Не удалось загрузить файл: " + err.message);
      } finally {
        setIsLoading(false);
      }
    };

    loadExcelFile();
  }, [excelPath]);

  // Обновление данных при смене листа
  useEffect(() => {
    if (!workbook || !activeSheet) return;
    const ws = workbook.Sheets[activeSheet];
    const jsonData = XLSX.utils.sheet_to_json(ws, { header: 1, defval: "" });

    // Добавляем одну пустую строку если её нет
    const dataWithEmptyRow = jsonData.length > 0 ? [...jsonData, Array(Math.max(...jsonData.map(r => r.length), 1)).fill("")] : [[""]];
    setData(dataWithEmptyRow);
  }, [workbook, activeSheet]);

  const handleCellChange = (rowIndex, colIndex, value) => {
    const newData = [...data];
    if (!newData[rowIndex]) newData[rowIndex] = [];
    newData[rowIndex][colIndex] = value;
    setData(newData);
  };

  // Функция добавления новой строки
  const addNewRow = () => {
    const newData = [...data];
    const maxCols = Math.max(...data.map((r) => r.length), 1);
    const newRow = Array(maxCols).fill("");
    newData.push(newRow);
    setData(newData);
  };

  const saveFile = () => {
  if (!workbook || !activeSheet) return;

  // Форматируем текущую дату и время: YYYYMMDD_HH-MM-SS
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');

  const timestamp = `${year}${month}${day}_${hours}-${minutes}-${seconds}`;
  const fileName = `data_${timestamp}.xlsm`;

  // Сохраняем все строки кроме последней пустой (если она действительно пустая)
  const dataToSave = data.filter((row, index) =>
    index < data.length - 1 || row.some(cell => cell !== "")
  );

  const ws = XLSX.utils.aoa_to_sheet(dataToSave);
  workbook.Sheets[activeSheet] = ws;

  // Сохраняем как .xlsm (с поддержкой макросов)
  XLSX.writeFile(workbook, fileName, {
    bookType: "xlsm", // ← важно для .xlsm
    type: "binary",
  });
};

  const getColLetter = (colIndex) => {
    let letter = "";
    let n = colIndex + 1;
    while (n > 0) {
      let mod = (n - 1) % 26;
      letter = String.fromCharCode(65 + mod) + letter;
      n = Math.floor((n - 1) / 26);
    }
    return letter;
  };

  const maxCols = Math.max(...data.map((r) => r.length), 1);

  const getGridTemplateColumns = () => {
    const widths = Array.from({ length: maxCols }, (_, i) => colWidths[i] || 100);
    return `44px ${widths.map(w => `${w}px`).join(" ")}`;
  };

  const startResize = (colIndex, e) => {
    e.preventDefault();
    const startX = e.clientX;
    const startWidth = colWidths[colIndex] || 100;

    const doResize = (moveEvent) => {
      const newWidth = startWidth + (moveEvent.clientX - startX);
      setColWidths(prev => ({ ...prev, [colIndex]: Math.max(60, newWidth) }));
    };

    const stopResize = () => {
      document.removeEventListener("mousemove", doResize);
      document.removeEventListener("mouseup", stopResize);
    };

    document.addEventListener("mousemove", doResize);
    document.addEventListener("mouseup", stopResize);
  };

  return (
    <div className={styles.page}>
      <TopPanel type={1} setPage={setPage} />

      <div className={styles.common_block}>
        <Header>Редактор Excel</Header>

        <div className={styles.controls}>
          <button onClick={fetchCurrentExcelPath} disabled={isLoading}>
            {isLoading ? "Загрузка..." : "📥 Загрузить Excel"}
          </button>
          <button onClick={addNewRow} disabled={!workbook}>
            ➕ Добавить строку
          </button>
          <button onClick={saveFile} disabled={!workbook}>
            💾 Сохранить изменения
          </button>
        </div>

        {sheetNames.length > 0 && (
          <div className={styles.tabs}>
            {sheetNames.map((name) => (
              <button
                key={name}
                className={activeSheet === name ? styles.activeTab : styles.tab}
                onClick={() => setActiveSheet(name)}
              >
                {name}
              </button>
            ))}
          </div>
        )}

        {data.length > 0 && (
          <div className={styles.tableOuterContainer}>
            <div
              className={styles.excelGrid}
              style={{ gridTemplateColumns: getGridTemplateColumns() }}
            >
              {/* Угловая ячейка */}
              <div className={styles.corner}></div>

              {/* Заголовки колонок */}
              {Array.from({ length: maxCols }, (_, i) => (
                <div key={`col-header-${i}`} className={styles.colHeader}>
                  {getColLetter(i)}
                  <div
                    className={styles.resizeHandle}
                    onMouseDown={(e) => startResize(i, e)}
                  />
                </div>
              ))}

              {/* Строки данных */}
              {data.map((row, rowIndex) => (
                <React.Fragment key={`row-${rowIndex}`}>
                  <div className={styles.rowHeader}>{rowIndex + 1}</div>
                  {Array.from({ length: maxCols }, (_, colIndex) => {
                    const cellValue = row[colIndex];
                    return (
                      <div key={`cell-${rowIndex}-${colIndex}`} className={styles.cell}>
                        <input
                          type="text"
                          value={cellValue == null ? "" : String(cellValue)}
                          onChange={(e) =>
                            handleCellChange(rowIndex, colIndex, e.target.value)
                          }
                        />
                      </div>
                    );
                  })}
                </React.Fragment>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}