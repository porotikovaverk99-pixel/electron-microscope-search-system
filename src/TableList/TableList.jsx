import React, { useState, useRef } from 'react';
import List from '../List/List.jsx';
import Modal from '../Modal/Modal.jsx';
import Input from '../Input/Input.jsx';
import Button from '../Button/Button.jsx';
import Header from '../Header/Header.jsx';
import SuccessText from '../SuccessText/SuccessText.jsx';
import styles from './TableList.module.css';

const TableList = ({
  title,
  columns,
  fetchData,
  fetchDelete,
  fetchCreate,
  initialInputs,
  emptyMessage,
  highlightComponent,
  entityName = 'элемента' // Добавляем параметр для названия сущности
}) => {
  const [inputs, setInputs] = useState(initialInputs);
  const [isSuccess, setIsSuccess] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [filteredData, setFilteredData] = useState([]);
  const listRef = useRef();

  // Обработчик изменения поискового запроса
  const handleSearchChange = (value) => {
    setSearchQuery(value);
    if (listRef.current) {
      listRef.current.loadData(); // Принудительно перезагружаем данные
    }
  };

  // Фильтрация данных
  const filterData = (data) => {
    if (!searchQuery) return data;
    return data.filter(item =>
      columns.some(column => {
        const value = item[column.key]?.toString().toLowerCase() || '';
        return value.includes(searchQuery.toLowerCase());
      })
    );
  };

  // Обработчик загрузки данных
  const handleLoadData = async () => {
    try {
      const data = await fetchData();
      setFilteredData(filterData(data));
    } catch (error) {
      console.error('Ошибка загрузки данных:', error);
    }
  };

  const handleSubmit = async () => {
    const formData = {};
    inputs.forEach(input => {
      formData[input.id] = input.value;
    });

    try {
      await fetchCreate(formData);
      setIsSuccess(true);
      handleLoadData(); // Используем наш обработчик загрузки
    } catch (error) {
      console.error('Creation failed:', error);
    }
  };

  const handleInputChange = (id, value) => {
    setInputs(prev => prev.map(input =>
      input.id === id ? { ...input, value } : input
    ));
  };

  const columnsWithHighlight = columns.map(column => ({
    ...column,
    render: column.render || ((value) =>
      highlightComponent ? highlightComponent({ text: value, search: searchQuery }) : value
    )
  }));

  return (
    <div className={styles.page_block}>
      <Header>{title}</Header>
      <div className={styles.controls}>
        <Button
          type="blue"
          onClick={() => {
            setIsModalOpen(true);
            setIsSuccess(false);
            setInputs(initialInputs.map(input => ({ ...input, value: '' })));
          }}
        >
          Создать
        </Button>
        <input
          className={styles.search}
          placeholder="Поиск..."
          value={searchQuery}
          onChange={(e) => handleSearchChange(e.target.value)}
        />
      </div>

      <List
        ref={listRef}
        fetchData={handleLoadData} // Используем наш обработчик
        fetchDelete={fetchDelete}
        columns={columnsWithHighlight}
        emptyMessage={emptyMessage}
        searchQuery={searchQuery}
      />

      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)}>
        <Header>Создание новой {entityName}</Header>
        <div className={styles.inputs_block}>
          {inputs.map(input => (
            <Input
              key={input.id}
              header={input.label}
              value={input.value}
              onChange={(e) => handleInputChange(input.id, e.target.value)}
              error={input.error}
              errorMessage={input.errorMessage}
            />
          ))}
        </div>
        {isSuccess ? (
          <SuccessText>{entityName} успешно создана</SuccessText>
        ) : (
          <Button
            type="blue"
            onClick={handleSubmit}
          >
            Создать
          </Button>
        )}
      </Modal>
    </div>
  );
};

export default TableList;