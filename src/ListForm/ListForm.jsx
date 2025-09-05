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

  // Открытие формы создания элемента
  function openElementForm() {
    setSelectedItem(null);
    setShowList(false);
  }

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

        // Загружаем данные всех связанных таблиц
        const refData = {};
        for (const fk of schemaData.foreign_keys || []) {
          refData[fk.to_table] = await loadReferenceData(fk.to_table);
        }
        setReferenceData(refData);

        // Создание фильтров на основе колонок
        const newFilters = schemaData.columns.reduce((acc, column) => {
          const filterId = column.name;
          const label = column.name;

          // Внешний ключ → мультиселект
          const fk = schemaData.foreign_keys?.find(
            (f) => f.from_column === column.name
          );

          // Проверка на дату по подстроке в имени
          if (column.name.toLowerCase().includes('date')) {
            acc.push({
              id: filterId,
              label,
              type: "date",
              valueFrom: "",
              valueTo: "",
            });
          }
          // Мультиселект
          else if (fk) {
            acc.push({
              id: filterId,
              label,
              type: "select",
              options: refData[fk.to_table]?.map((item) => ({
                id: item.id,
                name: item.name || String(item.id),
              })) || [],
              value: [],
              tableName: fk.to_table, // ✅ Передаём точное имя таблицы
            });
          }
          // Обычное поле
          else {
            acc.push({
              id: filterId,
              label,
              type: mapColumnType(column.type),
              value: "",
            });
          }

          return acc;
        }, []);

        setFilters(newFilters);
      } catch (error) {
        console.error("Error loading data:", error);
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

  // Колонки для отображения в таблице
  const listColumns = columns.map((column) => ({
    key: column.name,
    title: column.name.replace(/_/g, " "),
  }));

  // Применение фильтров
  const fetchFilteredBlocks = async () => {
    const transformedFilters = filters.reduce((acc, filter) => {
      if (Array.isArray(filter.value) && filter.value.length > 0) {
        acc.push({ [filter.id]: { in: filter.value } });
      } else if (filter.valueFrom || filter.valueTo) {
        const range = {};
        if (filter.valueFrom) range.gte = filter.valueFrom;
        if (filter.valueTo) range.lte = filter.valueTo;
        acc.push({ [filter.id]: range });
      } else if (filter.value !== "" && filter.value !== 0 && filter.value !== null) {
        acc.push({ [filter.id]: filter.value });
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
            <Header>{activeTable.replace(/_/g, " ")}</Header>
            <div className={styles.buttons_block}>
              {type === 5 && (
                <Button onClick={handleNewReport} content="Сформировать отчет" type="green" />
              )}
              {type !== 5 && (
                <Button onClick={openElementForm} content="Создать" type={type === 4 ? "blue" : (type === 5 ? "green" : "yellow")} />
              )}
              <Button content="Найти" onClick={fetchFilteredBlocks} type="white" />
              <Button onClick={clearAllFilters} content="Очистить" type="white" />
            </div>

            {filters.length > 0 && (
              <FiltersBlock filters={filters} setFilters={handleFilterChange} type={type} />
            )}

            <List
              activeTable={activeTable}
              fetchData={api.table.getAll}
              columns={listColumns}
              filters={listFilters}
              tableHeight="500px"
              emptyMessage="Нет данных"
              onRowClick={handleRowClick}
              type={type}
            />
          </div>
        </div>
      )}

      {showNewReport && <NewReport onBack={goBackToList} />}

      {!showList && !showNewReport && (
        <ElementForm item={selectedItem} activeTable={activeTable} setList={setShowList} />
      )}
    </div>
  );
}