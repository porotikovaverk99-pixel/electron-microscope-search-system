import React, { useState, useEffect } from "react";
import styles from "./EmployeeCreation.module.css";
import Header from '../Header/Header.jsx';
import SuccessText from '../SuccessText/SuccessText.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import arrow from '../images/Vector.png';
import { api } from '../api';

export default function EmployeeCreation(props) {

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const [inputs, setInputs] = useState([
        { id: 'surname', label: 'Фамилия', value: '', required: true, error: false, errorMessage: 'Не указана фамилия' },
        { id: 'name', label: 'Имя', value: '', required: true, error: false, errorMessage: 'Не указано имя' },
        { id: 'patronymic', label: 'Отчество', value: '', required: false, error: false, errorMessage: 'Не указано отчество' },
    ]);

    const [isSuccess, setIsSuccess] = useState(false); // Добавляем состояние успешного создания

    const handleSubmit = async (formData) => { // Принимаем formData как параметр
        try {
            const result = await api.employees.create(formData);
            console.log('Employee created with ID:', result.id);
            setIsSuccess(true); // Устанавливаем флаг успешного создания
        } catch (error) {
            console.error('Creation failed:', error);
            setIsSuccess(false); // Сбрасываем флаг при ошибке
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
                surname: inputs.find(input => input.id === 'surname').value,
                name: inputs.find(input => input.id === 'name').value,
                patronymic: inputs.find(input => input.id === 'patronymic').value
            };
            handleSubmit(formData); // Передаем formData в handleSubmit
        }
    };

    return (
        <div className={styles.common_block}>
            <span className={styles.arrow} onClick={() => props.setPage("list")}></span>

            <div className={styles.right_block}>
                <Header>Создание нового сотрудника</Header>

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

                {/* Условный рендеринг: показываем сообщение или кнопку */}
                {isSuccess ? (
                    <SuccessText>Сотрудник успешно создан</SuccessText>
                ) : (
                    <Button content={"Создать"} type={"blue"} onClick={handleCreateClick} />
                )}
            </div>
        </div>
    )
}