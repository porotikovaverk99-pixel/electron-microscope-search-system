import React, { useState, useEffect } from "react";
import styles from "./Magazine.module.css";
import TopPanel from "../TopPanel/TopPanel.jsx";
import * as XLSX from "xlsx";

export default function Magazine() {
  const [workbook, setWorkbook] = useState(null);
  const [sheetNames, setSheetNames] = useState([]);
  const [activeSheet, setActiveSheet] = useState("");
  const [data, setData] = useState([]);

  // Загрузка Excel-файла
  const loadFile = () => {
    fetch("/tests/test.xlsx")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.arrayBuffer();
      })
      .then((buffer) => {
        // ВАЖНО: для сохранения макросов — используем `cellNF: true` и `bookVBA: true`
        const wb = XLSX.read(buffer, {
          type: "array",
          bookVBA: true,  // сохраняет VBA-макросы (если есть)
          cellNF: true,   // сохраняет форматы ячеек
        });
        const names = wb.SheetNames;
        setWorkbook(wb);
        setSheetNames(names);
        setActiveSheet(names[0]);
      })
      .catch((err) => {
        console.error("Ошибка загрузки Excel:", err);
        alert("Не удалось загрузить файл: " + err.message);
      });
  };

  // Обновление данных при смене листа
  useEffect(() => {
    if (!workbook || !activeSheet) return;

    const ws = workbook.Sheets[activeSheet];
    const jsonData = XLSX.utils.sheet_to_json(ws, { header: 1, defval: "" });
    setData(jsonData);
  }, [workbook, activeSheet]);

  // Сохранение изменений
  const saveFile = () => {
    if (!workbook || !activeSheet) return;

    const ws = XLSX.utils.aoa_to_sheet(data);
    workbook.Sheets[activeSheet] = ws;

    // Сохраняем с опциями для макросов
    XLSX.writeFile(workbook, "Отредактировано_Тест.xlsx", {
      bookType: "xlsx",
      bookSST: false,
      type: "binary",
    });
  };

  // Редактирование ячейки
  const handleCellChange = (rowIndex, colIndex, value) => {
    const newData = [...data];
    if (!newData[rowIndex]) newData[rowIndex] = [];
    newData[rowIndex][colIndex] = value;
    setData(newData);
  };

  // Генерация букв: A, B, ..., Z, AA...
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

  return (
    <div className={styles.page}>
      <TopPanel type={1} />

      <div className={styles.common_block}>
        <h2>📊 Редактор Excel</h2>

        <div className={styles.controls}>
          <button onClick={loadFile}>📥 Загрузить Excel</button>
          <button onClick={saveFile} disabled={!workbook}>
            💾 Сохранить изменения
          </button>
        </div>

        {/* Вкладки */}
        {sheetNames.length > 0 && (
          <div className={styles.tabs}>
            {sheetNames.map((name) => (
              <button
                key={name}
                className={
                  activeSheet === name ? styles.activeTab : styles.tab
                }
                onClick={() => setActiveSheet(name)}
              >
                {name}
              </button>
            ))}
          </div>
        )}

        {/* Таблица с фиксированной высотой и скроллом */}
        {data.length > 0 && (
          <div className={styles.tableOuterContainer}>
            <div
              className={styles.excelGrid}
              style={{
                gridTemplateColumns: `40px repeat(${maxCols}, 100px)`,
              }}
            >
              {/* Угловая пустая ячейка */}
              <div className={styles.colHeader}></div>

              {/* Заголовки колонок */}
              {Array.from({ length: maxCols }, (_, i) => (
                <div key={`col-${i}`} className={styles.colHeader}>
                  {getColLetter(i)}
                </div>
              ))}

              {/* Строки */}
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