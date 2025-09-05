import React, { useState, useEffect } from "react";
import styles from "./PictureCreation.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';
import InfoBlock from '../InfoBlock/InfoBlock.jsx';
import { api } from '../api'; // Убедитесь, что api импортирован
import arrow from '../images/Vector.png';
import image1 from '../images/Снимок экрана 2025-05-07 182352.png';
import image2 from '../images/Снимок экрана 2025-05-07 182416.png';
import image3 from '../images/Снимок экрана 2025-05-07 182430.png';

export default function PictureCreation(props) {
    const { item, setPage } = props;
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [imageData, setImageData] = useState(null);

    var image = image1;
    if (item != null) {
    if (item.id == 1) {image = image2};
    if (item.id == 2) {image = image3}; }



    // Форматирование даты
    const datePart = item?.create_date?.split(' ')[0] || "";
    const indicator_defect = item?.indicator_defect === "Да";

    const [inputs, setInputs] = useState([
        { id: 'create_date', type: 'date', label: 'Дата создания', value: datePart, required: true, error: false, errorMessage: 'Не указана дата создания' },
        { id: 'path', label: 'Путь', value: item?.path || "", required: true, error: false, errorMessage: 'Не указан путь' },
        { id: 'describe', label: 'Описание', value: item?.describe || "", required: true, error: false, errorMessage: 'Не указано описание' },
    ]);

    const [save, setSave] = useState(false);

    const handleInputChange = (id, value) => {
        if (item != null) setSave(true);
        setInputs(prevInputs =>
            prevInputs.map(input => {
                if (input.id === id) {
                    const updatedInput = {
                        ...input,
                        value: value,
                        error: input.required && !value.trim(),
                        errorMessage: input.required && !value.trim()
                            ? input.errorMessage
                            : 'Не указано'
                    };
                    return updatedInput;
                }
                return input;
            })
        );
    };

    const validateInputs = () => {
        const updatedInputs = inputs.map(input => ({
            ...input,
            error: input.required && !input.value.trim(),
            errorMessage: input.required && !input.value.trim()
                ? input.errorMessage
                : 'Не указано'
        }));

        setInputs(updatedInputs);
        return !updatedInputs.some(input => input.error);
    };

    const handleCreateClick = async () => {
        if (validateInputs()) {
            try {
                setLoading(true);
                const formData = Object.fromEntries(
                    inputs.map(input => [input.id, input.value])
                );
                await api.pictures.Create(formData);
                setPage("list");
            } catch (err) {
                setError('Ошибка при создании изображения');
                console.error(err);
            } finally {
                setLoading(false);
            }
        }
    };

    const handleUpdateClick = async () => {
        if (validateInputs() && item?.id) {
            try {
                setLoading(true);
                const formData = Object.fromEntries(
                    inputs.map(input => [input.id, input.value])
                );
                await api.pictures.Update(item.id, formData);
                setSave(false);
            } catch (err) {
                setError('Ошибка при обновлении изображения');
                console.error(err);
            } finally {
                setLoading(false);
            }
        }
    };

    return (
        <div className={styles.common_block}>
            <span className={styles.arrow} onClick={() => setPage("list")}></span>

            <div className={styles.left_block}>
                <Header>{item == null ? "Создание нового снимка" : "Снимок"}</Header>

                {loading && <div className={styles.loading}>Загрузка...</div>}
                {error && <div className={styles.error}>{error}</div>}

                <div className={styles.inputs_block}>
                    <InfoBlock className={styles.info_block}>
                        {inputs.map(input => (
                            <Input
                                key={input.id}
                                header={input.label}
                                long={input.long}
                                value={input.value}
                                type={input.type}
                                onChange={(e) => handleInputChange(input.id, e.target.value)}
                                error={input.error}
                                errorMessage={input.errorMessage}
                            />
                        ))}
                    </InfoBlock>
                </div>

                {item == null && (
                    <Button
                        content={"Создать"}
                        type={"blue"}
                        onClick={handleCreateClick}
                        disabled={loading}
                    />
                )}
                {save && (
                    <Button
                        content={"Сохранить"}
                        type={"blue"}
                        onClick={handleUpdateClick}
                        disabled={loading}
                        className={styles.btn}
                    />
                )}
            </div>

            {item != null && (

                <div className={styles.right_block}>
                    <div className={styles.image}>
                            <img
                                src={image}
                            />
                    </div>
                </div>

            )}
        </div>
    );
}