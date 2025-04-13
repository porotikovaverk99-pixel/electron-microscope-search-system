import React, { useState } from "react";
import styles from "./PictureCreation.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import arrow from '../images/Vector.png';

export default function PictureCreation(props) {

    const [inputs, setInputs] = useState([
        { id: 'code', label: 'Код', value: '', required: true, error: false, errorMessage: 'Не указан код' },
        { id: 'name', label: 'Наименование', value: '', required: true, error: false, errorMessage: 'Не указано наименование' },
        { id: 'path', label: 'Путь', value: '', required: true, error: false, errorMessage: 'Не указан путь' },
    ]);

    const handleInputChange = (id, value) => {
      setInputs(prevInputs => {
        return prevInputs.map(input => {
          if (input.id === id) {
            const updatedInput = { ...input, value: value };
            // Валидируем только это поле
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
            // Здесь можно отправить данные на сервер
            console.log('Форма валидна, данные:', inputs);
        } else {
            console.log('Форма невалидна, есть ошибки');
        }
    };

    return (
        <div className={styles.common_block}>

            <span className={styles.arrow} onClick={() => props.setPage("list")}></span>

            <div className={styles.right_block}>

                <Header>Создание нового снимка</Header>

                <div className={styles.inputs_block}>

                    <InfoBlock>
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
                    </InfoBlock>
                </div>
                <Button content={"Создать"} type={"blue"} onClick={handleCreateClick} />

            </div>
        </div>
    )
}