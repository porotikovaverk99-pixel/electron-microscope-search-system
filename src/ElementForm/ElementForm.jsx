import React, { useState, useEffect } from "react";
import styles from "./ElementForm.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import { api } from '../api';
import arrow from '../images/Vector.png';

export default function ElementForm(props) {
    const { item, activeTable, setList } = props;
    const [schema, setSchema] = useState([]);
    const [dataItem, setDataItem] = useState([]);
    const [save, setSave] = useState(false);
    const [inputs, setInputs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [referenceData, setReferenceData] = useState({});

    var id = 0;
    if (item != null) {id = item.id};

    const loadReferenceData = async (tableName) => {
    try {
      const response = await fetch(`http://127.0.0.1:5000/api/tables/${tableName}`);
      const tableData = await response.json();

      // Проверяем различные возможные поля для отображения
      return tableData.data?.map(item => {
        // Пробуем найти поле для отображения (name, title, или первое строковое поле)
        const displayField =
          item.name ? 'name' :
          item.title ? 'title' :
          Object.keys(item).find(key => typeof item[key] === 'string');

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


    useEffect(() => {
        const loadSchema = async () => {
            try {
                setLoading(true);
                const response = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}/schema`);
                const data = await response.json();

                const responseItem = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}/${id}`);
                const dataItem = await responseItem.json();
                setDataItem(dataItem)

                if (data && data.columns) {
                    setSchema(data.columns);
                    // Сразу преобразуем колонки в inputs
                    const initialInputs = data.columns.map(column => ({
                        id: column.name,
                        label: column.name,
                        value: dataItem[column.name],
                        required: column.not_null,
                        type: column.type,
                        error: false,
                        errorMessage: `Поле ${column.name} обязательно для заполнения`
                    }));
                    setInputs(initialInputs);

                    const refData = {};
      for (const fk of data.foreign_keys || []) {
        refData[fk.to_table] = await loadReferenceData(fk.to_table);
      }
      setReferenceData(refData);


                    // 3. Создаем фильтры
      const newInputs = data.columns.reduce((acc, column) => {

        let label = column.name;
        let filterId = column.name;

        const fk = data.foreign_keys?.find(f => f.from_column === column.name);

        if (fk) {
          // Для foreign key создаем select
          acc.push({
            id: filterId, // Используем измененный ID
            label: label, // Используем измененный label
            type: 'select',
            options: refData[fk.to_table]?.map(item => ({
              id: item.id,
              name: item.name || String(item.id)
            })) || [],
        required: column.not_null,
            value: dataItem[filterId]
          });
        } else {
          // Для обычных колонок
          acc.push({
                        id: filterId,
                        label: label,
                        value: dataItem[filterId],
                        required: column.not_null,
                        type: mapColumnType(column.type),
                        error: false,
                        errorMessage: `Поле ${column.name} обязательно для заполнения`
                    });
        }

        return acc;
      }, []);

        console.log(newInputs)

        setInputs(newInputs);

                }
            } catch (error) {
                console.error("Error loading schema:", error);
                setError(error.message);
            } finally {
                setLoading(false);
            }
        };

        if (activeTable) {
            loadSchema();
        }
    }, [activeTable]);

    const mapColumnType = (sqlType) => {
    if (!sqlType) return 'text';
    sqlType = sqlType.toLowerCase();

    if (sqlType.includes('int') || sqlType.includes('num') || sqlType.includes('float')) {
      return 'number';
    }
    if (sqlType.includes('date') || sqlType.includes('time')) {
      return 'date';
    }
    if (sqlType.includes('bool')) {
      return 'checkbox';
    }
    return 'text';
  };

    const handleInputChange = (id, value) => {
        setSave(true);
        setInputs(prevInputs =>
            prevInputs.map(input => {
                if (input.id === id) {
                    const updatedInput = {
                        ...input,
                        value: value,
                        error: input.required && !value.trim()
                    };
                    return updatedInput;
                }
                return input;
            })
        );
    };

    function cancelChanges() {
  const updatedInputs = inputs.map(input => {
    return {
      ...input,
      value: dataItem[input.id] !== undefined ? dataItem[input.id] : '', // Восстанавливаем значение из dataItem
    };
  });
  setInputs(updatedInputs); // Обновляем состояние inputs (предполагается, что у вас есть функция setInputs)
  setSave(false);
}

    function createElement() {
        if (validateInputs()) {

        }
    }

    async function saveChanges() {
        if (validateInputs()) {
  try {
    var requestData = {}; // Изменяем на объект, а не массив
    inputs.forEach(input => { // Используем forEach вместо map
      if (!(input.id.startsWith('id_') && input.id.endsWith('_name'))) {
        let value = input.value;

        // Проверяем, является ли значение числом и преобразуем
        if (!isNaN(parseFloat(input.value)) && isFinite(input.value)) {
          value = parseFloat(input.value);
        }

        requestData[input.id] = value; // Добавляем пару ключ-значение в объект
      }
    });


    // Выполняем PUT запрос
    const response = await fetch(`http://127.0.0.1:5000/api/tables/${activeTable}/${item.id}`, { // Используйте activeTable
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const responseData = await response.json();
    console.log('Success:', responseData);
    // Добавьте здесь логику обработки успешного ответа, например, обновление состояния или отображение уведомления

    setSave(false); // Устанавливаем save в false после успешного запроса

  } catch (error) {
    console.error('Error:', error);
    // Добавьте здесь логику обработки ошибок, например, отображение сообщения об ошибке пользователю
  }}
}


     const validateInputs = () => {
        let isValid = true;
        const updatedInputs = inputs.map(input => {
            const valueStr = input.value;

            if (valueStr == '' || valueStr == undefined || valueStr == null) {

                isValid = false;
                return { ...input, error: true, errorMessage: input.errorMessage };
            } else {
                return { ...input, error: false, errorMessage: 'Не указано' };
            }
        });

        setInputs(updatedInputs);
        return isValid;
    };


    if (loading) return <div>Loading form...</div>;
    if (error) return <div>Error: {error}</div>;

    return (
  <div className={styles.common_block}>
    <span className={styles.arrow} onClick={() => setList(true)}></span>

    <div className={styles.left_block}>
      <Header>
        {item == null ? `${activeTable} creation` : `${activeTable} element`}
      </Header>

      <div className={styles.inputs_block}>
        <InfoBlock className={styles.info_block}>
          {inputs.map(input => {
            if (input.id !== "id" && !(input.id.startsWith('id_') && input.id.endsWith('_name'))) {
              return (
                input.type === 'text' || input.type === 'number' ? (
                  <Input
                    key={input.id}
                    type={input.type}
                    header={input.label}
                    value={input.value}
                    onChange={(e) => handleInputChange(input.id, e.target.value)}
                    error={input.error}
                    errorMessage={input.errorMessage}
                  />
                ) : input.type === 'select' ? (
                  <div className={styles.select_block}>
                    <label className={styles.select_header} htmlFor={input.id}>{input.label}:</label>
                    <select
                      id={input.id}
                      value={input.value}
                      onChange={(event) => handleInputChange(input.id, event.target.value)}
                    >
                      <option value="" className={styles.option}>{"Не выбрано"}</option>
                      {input.options && input.options.map(option => (
                        <option className={styles.option} key={option.id} value={option.id}>{option.name}</option>
                      ))}
                    </select>

                  </div>
                ) : null
              );
            }
            return null; // Возвращаем null, если не нужно отображать этот input
          })}
        </InfoBlock>

      </div>
      {save && item != null && <div className={styles.btnBlock}><Button onClick={cancelChanges} content="Отменить">Отменить</Button><Button onClick={saveChanges} content="Сохранить" type="blue">Сохранить</Button></div>}
      {item == null && <Button onClick={createElement} type="blue" content="Создать">Создать</Button>}
    </div>
  </div>
);
}