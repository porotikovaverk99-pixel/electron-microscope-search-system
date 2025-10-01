// src/ListForm/ListForm.jsx
import React, { useState, useEffect } from "react";
import styles from "./ListForm.module.css";
import Header from "../Header/Header.jsx";
import Button from "../Button/Button.jsx";
import List from "../List/List.jsx";
import FiltersBlock from "../FiltersBlock/FiltersBlock.jsx";
import ElementForm from "../ElementForm/ElementForm.jsx";
import NewReport from "../NewReport/NewReport.jsx";
import { api } from "../api";
import { tableNamesMap } from '../utils/tableNamesMap';

export default function ListForm({ activeTable, type }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [columns, setColumns] = useState([]);
  const [selectedItem, setSelectedItem] = useState(null);
  const [foreignKeys, setForeignKeys] = useState([]);
  const [filters, setFilters] = useState([]);
  const [listFilters, setListFilters] = useState([]);
  const [showList, setShowList] = useState(true);
  const [showNewReport, setShowNewReport] = useState(false);
  const [referenceData, setReferenceData] = useState({});
  const [tableComments, setTableComments] = useState([]);

  // Обработчик изменения фильтров
  const handleFilterChange = (id, value) => {
    setFilters((prevFilters) =>
      prevFilters.map((filter) => {
        if (filter.id === id) {
          return { ...filter, value };
        }
        if (id === `${filter.id}_from`) {
          return { ...filter, valueFrom: value };
        }
        if (id === `${filter.id}_to`) {
          return { ...filter, valueTo: value };
        }
        return filter;
      })
    );
  };

  // Очистка всех фильтров
  const clearAllFilters = () => {
    setFilters((prevFilters) =>
      prevFilters.map((filter) => ({
        ...filter,
        value: "",
        valueFrom: "",
        valueTo: "",
      }))
    );
    setListFilters([]);
  };

  // Загрузка данных справочника
  const loadReferenceData = async (tableName) => {
    try {
      const response = await fetch(`http://127.0.0.1:5000/api/tables/${tableName}`);
      const tableData = await response.json();
      return tableData.data || [];
    } catch (error) {
      console.error(`Error loading ${tableName}:`, error);
      return [];
    }
  };

  // Загрузка схемы и данных таблицы
  useEffect(() => {
    const loadSchemaAndData = async () => {
      try {
        setLoading(true);

        const schemaResponse = await fetch(
          `http://127.0.0.1:5000/api/tables/${activeTable}/schema`
        );
        const schemaData = await schemaResponse.json();

        if (!schemaData?.columns) {
          throw new Error("Invalid schema data");
        }

        setColumns(schemaData.columns);
        setForeignKeys(schemaData.foreign_keys || []);

        // Безопасная загрузка русских названий
        const columnsResponse = await fetch(
          `http://127.0.0.1:5000/api/tables/TableComments/columns?table_name=${activeTable}`
        );

        let columnsData = [];
        if (columnsResponse.ok) {
          try {
            columnsData = await columnsResponse.json();
            if (!Array.isArray(columnsData)) {
              console.warn(`Данные для TableComments не являются массивом:`, columnsData);
              columnsData = [];
            }
          } catch (parseError) {
            console.warn("Ошибка парсинга JSON для TableComments:", parseError);
            columnsData = [];
          }
        } else {
          console.warn(`API вернул статус ${columnsResponse.status} для TableComments`);
        }

        setTableComments(columnsData);
        console.log(tableComments);

        // Загружаем данные всех связанных таблиц
        const refData = {};
        for (const fk of schemaData.foreign_keys || []) {
          refData[fk.to_table] = await loadReferenceData(fk.to_table);
        }
        setReferenceData(refData);

        // --- 🔥 ГЕНЕРАЦИЯ listColumns — АВТОМАТИЧЕСКИЙ ПРОЦЕСС ДЛЯ ВСЕХ *_name ---
        const listColumns = [];

        // Создаём словарь: "name_laboratory" → "name_laboratory_name"
        const nameFieldMap = {};
        schemaData.columns.forEach(col => {
          if (col.name.endsWith("_name")) {
            const baseName = col.name.slice(0, -5); // убираем "_name"
            nameFieldMap[baseName] = col.name; // map["name_laboratory"] = "name_laboratory_name"
          }
        });

        // Формируем listColumns
        schemaData.columns.forEach(column => {
          // Если это техническое поле вида "name_laboratory" — пропускаем
          if (column.name in nameFieldMap) {
            return; // Пропускаем, потому что покажем его "_name" версию
          }

          // Если это поле "_name" — добавляем его как отдельную колонку
          if (column.name.endsWith("_name")) {
            const baseName = column.name.slice(0, -5); // "name_laboratory"

            // Ищем русское название из tableComments
            const comment = columnsData.find(c => c.column_name === baseName)?.comment;
            console.log(columnsData);
            console.log(comment);

            const title = comment || baseName.replace(/^name_/, "").replace(/_/g, " ");

            listColumns.push({
              key: column.name,
              title: title,
              render: (value, item) => {
                if (value) return value;
                // Если значение null — показываем код из базового поля
                const code = item[baseName];
                return "-";
              },
            });
            return;
          }

          // Все остальные поля — добавляем как есть
          const comment = columnsData.find(c => c.column_name === column.name)?.comment;
          listColumns.push({
            key: column.name,
            title: comment || column.name.replace(/_/g, " "),
          });
        });

        // --- ГЕНЕРАЦИЯ ФИЛЬТРОВ — АВТОМАТИЧЕСКИЙ ПРОЦЕСС ДЛЯ ВСЕХ *_name ---
        const newFilters = [];

        schemaData.columns.forEach(column => {
          const filterId = column.name;
          const label = column.name;

          const fk = schemaData.foreign_keys?.find(
            (f) => f.from_column === column.name
          );

          if (column.name.toLowerCase().includes('date')) {
            newFilters.push({
              id: filterId,
              label,
              type: "date",
              valueFrom: "",
              valueTo: "",
            });
          } else if (fk) {
            // Если это поле вида "name_laboratory" — фильтруем по "name_laboratory_name"
            if (column.name in nameFieldMap) {
              const nameField = nameFieldMap[column.name]; // "name_laboratory_name"
              newFilters.push({
                id: nameField,
                label: column.name.replace(/^name_/, "").replace(/_/g, " "),
                type: "select",
                options: refData[fk.to_table]?.map((item) => ({
                  id: item.name,
                  name: item.name || String(item.id),
                })) || [],
                value: [],
                tableName: fk.to_table,
              });
              return; // Пропускаем обычный фильтр по ID
            }

            // Обычный фильтр по ID (если не _name)
            newFilters.push({
              id: filterId,
              label,
              type: "select",
              options: refData[fk.to_table]?.map((item) => ({
                id: item.id,
                name: item.name || String(item.id),
              })) || [],
              value: [],
              tableName: fk.to_table,
            });
          } else {
            newFilters.push({
              id: filterId,
              label,
              type: mapColumnType(column.type),
              value: "",
            });
          }
        });

        setFilters(newFilters);
        setListColumns(listColumns);

      } catch (error) {
        console.error("Error loading schema and data:", error);
        setError(error.message);
      } finally {
        setLoading(false);
      }
    };

    setShowList(true);
    setShowNewReport(false);
    loadSchemaAndData();
  }, [activeTable]);

  // Определение типа поля
  const mapColumnType = (sqlType) => {
    if (!sqlType) return "text";
    sqlType = sqlType.toLowerCase();
    if (sqlType.includes("int") || sqlType.includes("num") || sqlType.includes("float")) {
      return "number";
    }
    if (sqlType.includes("bool")) {
      return "checkbox";
    }
    return "text";
  };

  // Колонки для отображения в таблице — теперь генерируются динамически
  const [listColumns, setListColumns] = useState([]);

  const fetchFilteredBlocks = async () => {
  const transformedFilters = filters.reduce((acc, filter) => {
    // Обрабатываем filter.id: удаляем последнюю часть после второго "_"
    let key = filter.id;
    const parts = key.split('_');
    if (parts.length >= 3) {
      // Оставляем всё, кроме последней части (например, ['name', 'fixative', 'name'] → ['name', 'fixative'])
      key = parts.slice(0, -1).join('_');
    }

    if (Array.isArray(filter.value) && filter.value.length > 0) {
      acc.push({ [key]: { in: filter.value } });
    } else if (filter.valueFrom || filter.valueTo) {
      const range = {};
      if (filter.valueFrom) range.gte = filter.valueFrom;
      if (filter.valueTo) range.lte = filter.valueTo;
      acc.push({ [key]: range });
    } else if (filter.value !== "" && filter.value !== 0 && filter.value !== null) {
      acc.push({ [key]: filter.value });
    }
    return acc;
  }, []);
  setListFilters(transformedFilters);
};

  // Клик по строке
  const handleRowClick = (item) => {
    setSelectedItem(item);
    setShowList(false);
  };

  // Открытие формы отчёта
  const handleNewReport = () => {
    setShowNewReport(true);
  };

  // Возврат к списку
  const goBackToList = () => {
    setShowNewReport(false);
    setShowList(true);
  };

  if (loading) return <div>Загрузка...</div>;
  if (error) return <div>Ошибка: {error}</div>;

  return (
    <div>
      {showList && !showNewReport && (
        <div className={styles.page_block}>
          <div>
            <Header>{tableNamesMap[activeTable] || activeTable.replace(/_/g, " ")}</Header>
            <div className={styles.buttons_block}>
              {type === 5 && (
                <Button onClick={handleNewReport} content="Сформировать отчет" type="green" />
              )}

              <Button content="Найти" onClick={fetchFilteredBlocks} type={type === 4 ? "blue" : (type === 5 ? "white" : "yellow")} />
              <Button onClick={clearAllFilters} content="Очистить" type="white" />
            </div>

            {filters.length > 0 && (
              <FiltersBlock filters={filters} setFilters={handleFilterChange} type={type} tableComments={tableComments}/>
            )}

            <List
              activeTable={activeTable}
              fetchData={api.table.getAll}
              columns={listColumns}
              filters={listFilters}
              emptyMessage="Нет данных"
              onRowClick={handleRowClick}
              type={type}
              tableComments={tableComments}
            />
          </div>
        </div>
      )}

      {showNewReport && <NewReport onBack={goBackToList} />}

      {!showList && !showNewReport && (
        <ElementForm item={selectedItem} activeTable={activeTable} setList={setShowList} type={type} />
      )}
    </div>
  );
}