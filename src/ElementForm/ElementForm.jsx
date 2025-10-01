// src/ElementForm/ElementForm.jsx
import React, { useState, useEffect } from "react";
import styles from "./ElementForm.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import arrow from '../images/back.svg';
import MultiSelectModal from '../MultiSelectModal/MultiSelectModal.jsx';
import { tableNamesMapOne } from '../utils/tableNamesMap';
import { api } from "../api";

export default function ElementForm(props) {
  // 👇 Все useState — строго в начале компонента
  const [schema, setSchema] = useState([]);
  const [dataItem, setDataItem] = useState({});
  const [save, setSave] = useState(false);
  const [inputs, setInputs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [referenceData, setReferenceData] = useState({});
  const [activeModal, setActiveModal] = useState(null);
  const [zoomedImage, setZoomedImage] = useState(null); // для увеличения

  const { item, activeTable, setList, type } = props;
  const id = item ? item.id : null;

  const loadReferenceData = async (tableName) => {
    try {
      const tableData = await api.table.getAll(tableName, [], 1, 9999);;
      return tableData.data?.map(item => {
        var displayField =
          item.name ? 'name' :
          item.title ? 'title' :
          Object.keys(item).find(key => typeof item[key] === 'string');

        if (tableName == "Block") {displayField = "id"}
        if (tableName == "Worker") {displayField = "id"}
        return {
          ...item,
          _displayValue: displayField ? item[displayField] : String(item.id)
        };
      }) || [];
    } catch (error) {
      console.error(`Error loading ${tableName}:`, error);
      return [];
    }
  };

  const mapColumnType = (column) => {
    if (column.name.toLowerCase().includes('date')) return 'date';
    const sqlType = column.type?.toLowerCase() || '';
    if (sqlType.includes('int') || sqlType.includes('num') || sqlType.includes('float')) return 'number';
    if (sqlType.includes('bool')) return 'checkbox';
    return 'text';
  };

  useEffect(() => {
    const loadSchema = async () => {
      try {
        setLoading(true);

        const schemaResponse = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}/schema`);
        const schemaData = await schemaResponse.json();

        const commentsResponse = await fetch(
          `http://127.0.0.1:5000/api/tables/TableComments/columns?table_name=${activeTable}`
        );
        let tableComments = [];
        if (commentsResponse.ok) {
          tableComments = await commentsResponse.json();
        }

        const commentMap = {};
        tableComments.forEach(item => {
          if (item.column_name && item.comment) {
            commentMap[item.column_name] = item.comment;
          }
        });

        let itemData = {};
        if (id) {
          const itemResponse = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}/${id}`);
          itemData = await itemResponse.json();
        }

        setDataItem(itemData);
        console.log(itemData);

        if (!schemaData?.columns) throw new Error("Invalid schema data");
        setSchema(schemaData.columns);

        const refData = {};
        for (const fk of schemaData.foreign_keys || []) {
          refData[fk.to_table] = await loadReferenceData(fk.to_table);
        }
        setReferenceData(refData);

        const initialInputs = schemaData.columns.map(column => {
          let label = column.name.replace(/_/g, ' ');

          if (commentMap[column.name]) {
            label = commentMap[column.name];
          } else if (column.name.endsWith('_name')) {
            const baseName = column.name.slice(0, -5);
            if (commentMap[baseName]) {
              label = commentMap[baseName].toLowerCase();
            } else {
              label = baseName.replace(/^name_/, '').replace(/_/g, ' ').toLowerCase();
            }
          }

          const type = mapColumnType(column);
          const value = id ? (itemData[column.name] ?? '') : '';
          const fk = schemaData.foreign_keys?.find(f => f.from_column === column.name);

          console.log(refData);

          return {
            id: column.name,
            label: label.toLowerCase(),
            value: value,
            required: column.not_null,
            type: type,
            error: false,
            errorVisible: false,
            errorMessage: `Поле "${label}" обязательно для заполнения`,
            tableName: fk?.to_table || null,
            options: fk ? refData[fk.to_table] || [] : [],
          };
        });

        setInputs(initialInputs);
      } catch (err) {
        console.error("Ошибка загрузки схемы:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    if (activeTable) loadSchema();
  }, [activeTable, id]);

  const handleInputChange = (id, value) => {
    setSave(true);
    setInputs(prevInputs =>
      prevInputs.map(input => {
        if (input.id === id) {
          const hasValue = value !== undefined && value !== null && value.toString().trim() !== '';
          return {
            ...input,
            value: value,
            error: input.required && !hasValue,
            errorVisible: input.required && !hasValue,
          };
        }
        return input;
      })
    );
  };

  const cancelChanges = () => {
    const updatedInputs = inputs.map(input => ({
      ...input,
      value: id ? (dataItem[input.id] ?? '') : '',
      error: false,
      errorVisible: false
    }));
    setInputs(updatedInputs);
    setSave(false);
  };

  const validateInputs = () => {
    let isValid = true;
    const updatedInputs = inputs.map(input => {
      const valueStr = input.value;
      const hasValue = valueStr !== undefined && valueStr !== null && valueStr.toString().trim() !== '';

      if (input.required && !hasValue) {
        isValid = false;
        return {
          ...input,
          error: true,
          errorVisible: true,
        };
      }

      return {
        ...input,
        error: false,
        errorVisible: false,
      };
    });

    setInputs(updatedInputs);
    return isValid;
  };

  const saveChanges = async () => {
    if (!validateInputs()) return;

    try {
      const requestData = {};
      inputs.forEach(input => {
        if (input.id.startsWith('name_') && input.id.endsWith('_name')) return;
        let value = input.value;
        if (typeof value === 'string' && !isNaN(parseFloat(value)) && isFinite(value)) {
          value = parseFloat(value);
        }
        requestData[input.id] = value;
      });

      const url = id
        ? `http://127.0.0.1:5000/api/tables/${activeTable}/${id}`
        : `http://127.0.0.1:5000/api/tables/${activeTable}`;

      const method = id ? 'PUT' : 'POST';
      const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestData),
      });

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      const responseData = await response.json();
      console.log('Success:', responseData);
      setSave(false);
    } catch (error) {
      console.error('Error saving:', error);
      alert(`Ошибка сохранения: ${error.message}`);
    }
  };

  const createElement = async () => {
    if (!validateInputs()) return;

    try {
      const requestData = {};
      inputs.forEach(input => {
        if (input.id.startsWith('id_') && input.id.endsWith('_name')) return;
        let value = input.value;
        if (typeof value === 'string' && !isNaN(parseFloat(value)) && isFinite(value)) {
          value = parseFloat(value);
        }
        requestData[input.id] = value;
      });

      const response = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestData),
      });

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      const responseData = await response.json();
      console.log('Created:', responseData);
    } catch (error) {
      console.error('Error creating:', error);
      alert(`Ошибка создания: ${error.message}`);
    }
  };

  // Закрытие по клавише Esc
  useEffect(() => {
    const handleEsc = (e) => {
      if (e.key === 'Escape') {
        setZoomedImage(null);
      }
    };
    if (zoomedImage) {
      document.addEventListener('keydown', handleEsc);
      return () => document.removeEventListener('keydown', handleEsc);
    }
  }, [zoomedImage]);

  if (loading) return <div>Загрузка...</div>;
  if (error) return <div>Ошибка: {error}</div>;

  return (
    <div className={styles.common_block}>
      <div className={styles.header}>
        <img
          className={styles.arrow}
          src={arrow}
          onClick={() => setList(true)}
          alt="Назад"
        />
        <Header>{tableNamesMapOne[activeTable] || activeTable.replace(/_/g, " ")}</Header>
      </div>

      <div className={styles.main_block}>
        <div className={styles.left_block}>
          <div className={styles.inputs_block}>
            <InfoBlock className={styles.info_block} type={type}>
              {inputs.map(input => {
                if (input.id === "id") return null;
                if (input.id.startsWith('name_') && input.id.endsWith('_name')) return null;

                return (
                  <React.Fragment key={input.id}>
                    {input.tableName ? (
                      <>
                        <Input
                          header={input.label}
                          value={
                            input.value
                              ? input.options?.find(opt => opt.id === input.value)?._displayValue || 'Выбрано'
                              : 'Выбрать...'
                          }
                          placeholder="Выберите..."
                          onClick={() => input.tableName && setActiveModal(input.id)}
                          readOnly
                          type="text"
                          error={false}
                          errorMessage={"Поле обязательно для заполнения"}
                          errorVisible={false}
                          styleType={type}
                        />
                        {input.tableName && (
                          <MultiSelectModal
                            isOpen={activeModal === input.id}
                            onClose={() => setActiveModal(null)}
                            selected={input.value ? [input.value] : []}
                            title={`Выберите ${input.label}`}
                            tableName={input.tableName}
                            onApply={(selectedId) => handleInputChange(input.id, selectedId)}
                            type={type}
                            singleSelect={true}
                          />
                        )}
                      </>
                    ) : (
                      <Input
                        key={input.id}
                        type={input.type}
                        header={input.label}
                        value={input.value}
                        onChange={(e) => handleInputChange(input.id, e.target.value)}
                        error={input.error}
                        errorVisible={input.errorVisible}
                        errorMessage={input.errorMessage}
                        styleType={type}
                      />
                    )}
                  </React.Fragment>
                );
              })}
            </InfoBlock>
          </div>

          {(save && item) && (
            <div className={styles.btnBlock}>
              <Button onClick={cancelChanges} content="Отменить" type="white" />
              <Button onClick={saveChanges} content="Сохранить" type={type === 4 ? "blue" : (type === 5 ? "white" : "yellow")} />
            </div>
          )}

          {!item && (
            <Button onClick={createElement} type="blue" content="Создать" />
          )}
        </div>

        {/* Блок просмотра изображения — только для Metadata */}
        {activeTable === 'Metadata' && item?.name && (
          <div className={styles.image_preview_block}>
            <img
              src={`http://127.0.0.1:5000/api/image?name=${encodeURIComponent(item.name)}`}
              alt="Изображение"
              className={styles.image_preview}
              onClick={() => setZoomedImage(item.name)}
              onError={(e) => {
                e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iI2VlZSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTIiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiM5OTkiPk5vIEltYWdlPC90ZXh0Pjwvc3ZnPg==';
                e.target.alt = 'Изображение не загружено';
              }}
            />
          </div>
        )}
      </div>

      {/* Модальное окно увеличения */}
      {zoomedImage && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            width: '100vw',
            height: '100vh',
            backgroundColor: 'rgba(0, 0, 0, 0.9)',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            zIndex: 10000,
          }}
          onClick={() => setZoomedImage(null)}
        >
          <div style={{ position: 'relative' }}>
            <button
              style={{
                position: 'absolute',
                top: -40,
                right: 0,
                background: 'none',
                border: 'none',
                color: 'white',
                fontSize: '28px',
                cursor: 'pointer',
                padding: '5px',
              }}
              onClick={(e) => {
                e.stopPropagation();
                setZoomedImage(null);
              }}
            >
              ✕
            </button>
            <img
              src={`http://127.0.0.1:5000/api/image?name=${encodeURIComponent(zoomedImage)}`}
              alt="Увеличенное изображение"
              style={{
                maxHeight: '90vh',
                maxWidth: '90vw',
                objectFit: 'contain',
                border: '2px solid white',
              }}
              onError={(e) => {
                e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwIiBoZWlnaHQ9IjEwMCIgZmlsbD0iI2VlZSIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBmb250LWZhbWlseT0iQXJpYWwiIGZvbnQtc2l6ZT0iMTIiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiM5OTkiPk5vIEltYWdlPC90ZXh0Pjwvc3ZnPg==';
                e.target.alt = 'Изображение не загружено';
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}