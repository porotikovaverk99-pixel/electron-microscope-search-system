import React, { useState, useRef, useEffect } from "react";
import styles from "./ThemesList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import List from '../List/List.jsx';
import { api } from '../api';
import Modal from '../Modal/Modal.jsx';
import SuccessText from '../SuccessText/SuccessText.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import { HighlightText } from '../HighLightText/HighLightText.jsx';

export default function ThemesList() {
  const [inputs, setInputs] = useState([
    { id: 'name', label: 'Наименование', value: '', required: true, error: false, errorMessage: 'Не указано наименование' }
  ]);
  const [isSuccess, setIsSuccess] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [themes, setThemes] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [newData, setNewData] = useState(false); // Добавляем новое состояние
  const listRef = useRef();

  // Загрузка данных при монтировании
  useEffect(() => {
    const loadThemes = async () => {
      setIsLoading(true);
      try {
        const data = await api.themes.getAll();
        setThemes(data.data);
      } catch (error) {
        console.error('Ошибка загрузки тем:', error);
      } finally {
        setIsLoading(false);
      }
    };
    loadThemes();
  }, []);

  // Фильтрация данных на клиенте
  const filteredThemes = [];



  const handleSubmit = async (formData) => {
    try {
      const result = await api.themes.create(formData);
      console.log('Theme created with ID:', result.id);
      setIsSuccess(true);
      setNewData(true);
    } catch (error) {
      console.error('Creation failed:', error);
      setIsSuccess(false);
    }
  };

  const handleInputChange = (id, value) => {
    setInputs(prevInputs => {
      return prevInputs.map(input => {
        if (input.id === id) {
          const updatedInput = { ...input, value: value };
          if (updatedInput.required && !updatedInput.value.trim()) {
            updatedInput.error = true;
            updatedInput.errorMessage = input.errorMessage;
          } else {
            updatedInput.error = false;
            updatedInput.errorMessage = 'Не указано';
          }
          return updatedInput;
        }
        return input;
      });
    });
  };

  const validateInputs = () => {
    let isValid = true;
    const updatedInputs = inputs.map(input => {
      if (input.required && !input.value.trim()) {
        isValid = false;
        return { ...input, error: true, errorMessage: input.errorMessage };
      } else {
        return { ...input, error: false, errorMessage: 'Не указано' };
      }
    });

    setInputs(updatedInputs);
    return isValid;
  };

  const handleCreateClick = () => {
    if (validateInputs()) {
      const formData = {
        name: inputs.find(input => input.id === 'name').value,
      };
      handleSubmit(formData);
    }
  };

  const openModal = () => {
    setIsModalOpen(true);
    setIsSuccess(false);
    setInputs(prevInputs =>
      prevInputs.map(input => ({ ...input, value: '' }))
    );
  };

  const closeModal = () => {
    setIsModalOpen(false);
    setInputs(prevInputs =>
      prevInputs.map(input => ({ ...input, value: '' }))
    );
  };


    const columns = [
    {
      key: 'name',
      title: 'Наименование',
      render: (value) => <HighlightText text={value} search={searchQuery} />
    }
  ];

 return (
    <div className={styles.page_block}>
      <Header>Темы</Header>
      <div className={styles.buttons_block}>
        <Button content={"Создать"} type={"blue"} onClick={openModal}/>

      <input
        className={styles.search}
        placeholder={"Поиск"}
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
      />
      </div>


      {isLoading ? (
        <div className={styles.loading}>Загрузка...</div>
      ) : (
        <List
          fetchData={api.themes.getAll}
                    columns={columns}
                    tableHeight={"450px"}
                    emptyMessage="Темы не найдены"
                    newData={newData}
        />
      )}

      <Modal isOpen={isModalOpen} onClose={closeModal}>
        <Header>Создание новой темы</Header>
        <div className={styles.inputs_block}>
          <div>
            {inputs.map(input => (
              <Input
                key={input.id}
                header={input.label}
                value={input.value}
                onChange={(event) => handleInputChange(input.id, event.target.value)}
                error={input.error}
                errorMessage={input.errorMessage}
              />
            ))}
          </div>
        </div>
        {isSuccess ? (
          <>
            <SuccessText>Тема успешно создана</SuccessText>
          </>
        ) : (
          <Button
            content={"Создать"}
            type={"blue"}
            onClick={handleCreateClick}
          />
        )}
      </Modal>
    </div>
  );
}