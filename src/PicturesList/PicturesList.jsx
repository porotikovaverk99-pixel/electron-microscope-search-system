import React, { useState, useEffect } from "react";
import styles from "./PicturesList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import PictureCreation from '../PictureCreation/PictureCreation.jsx';
import List from '../List/List.jsx';
import { api } from '../api';

export default function PicturesList() {

  const [selectedItem, setSelectedItem] = useState(null);

  const [page, setPage] = useState("list");
    const [blocks, setBlocks] = useState([]);
    const columns = [
        { key: 'id', title: 'Код' },
        { key: 'create_date', title: 'Дата создания' },
        { key: 'path', title: 'Путь' },
        { key: 'name_worker', title: 'Сотрудник' },
        { key: 'indicator_defect', title: 'Дефект' },
        { key: 'describe', title: 'Описание' }
    ];

    const [filters, setFilters] = useState([
        { id: 'worker', label: 'Сотрудник', type: 'select', options: [], value: '' }
    ]);

    const [laboratories, setLaboratories] = useState([]);
    const [isLoading, setIsLoading] = useState(true); // Состояние загрузки
    const [isDataLoaded, setIsDataLoaded] = useState(false); // Добавляем новое состояние

    useEffect(() => {
    const fetchData = async () => {
        setIsLoading(true);
        try {

            const laboratoriesData = await api.laboratories.getAll();

            // Используем .data для получения массива
            setLaboratories(laboratoriesData.data);

            setFilters(prevFilters =>
                prevFilters.map(filter => {
                    switch (filter.id) {
                        case 'laboratory':
                            return { ...filter, options: laboratoriesData.data || [] };
                        default:
                            return filter;
                    }
                })
            );
            await fetchFilteredBlocks();
        } catch (error) {
            console.error("Ошибка при получении данных:", error);
        } finally {
            setIsLoading(false);
        }
    };

    fetchData();
}, []);

    const fetchFilteredBlocks = async () => {
        setIsLoading(true);
        setIsDataLoaded(false); // Сбрасываем состояние перед загрузкой новых данных
        // Создаем объект с фильтрами, которые будут переданы в API
        const filterParams = {};
        filters.forEach(filter => {
            if (filter.value) {
                filterParams[filter.id] = filter.value;
            }
        });

        try {
            // Используем api.blocks.getAll с параметрами фильтрации
            const data = await api.blocks.getAll(Object.keys(filterParams).length === 0 ? null : filterParams);
            setBlocks(data);
            setIsDataLoaded(true); // Устанавливаем состояние после получения данных
        } catch (error) {
            console.error("Ошибка при получении данных:", error);
        } finally {
            setIsLoading(false);
        }
    };

    const handleFilterChange = (id, value) => {
        setFilters(prevFilters =>
            prevFilters.map(filter =>
                filter.id === id ? { ...filter, value: value } : filter
            )
        );
    };

    const clearAllFilters = () => {
        setFilters(prevFilters =>
            prevFilters.map(filter => ({ ...filter, value: '' }))
        );
    };

    const createEmployee = () => {
        setSelectedItem(null); // Сохраняем данные выбранной строки в состоянии
        setPage("creation");
    };

    const handleRowClick = (item) => {
        setSelectedItem(item); // Сохраняем данные выбранной строки в состоянии
         setPage("creation");
    };

    return (
        <div className={styles.page_block}>
            {page === "list" &&
                <div>
                    <Header>Снимки</Header>
                    <div className={styles.buttons_block}>
                        <Button onClick={createEmployee} content={"Создать"} type={"blue"} />
                        <Button content={"Найти"} type={"white"} onClick={fetchFilteredBlocks} /> {/* Кнопка "Найти" */}
                        <Button onClick={clearAllFilters} content={"Очистить"} type={"white"} />
                    </div>
                    <FiltersBlock filters={filters} setFilters={handleFilterChange} />
                    {isLoading ? (
                        <div className={styles.loading}>Загрузка...</div>
                    ) : (
                        isDataLoaded ? ( // Добавляем проверку isDataLoaded
                            <List
                               fetchData={api.pictures.getAll}
                               onRowClick={handleRowClick}
                    columns={columns}
                    tableHeight={"450px"}
                    emptyMessage="Снимки не найдены"
                            />
                        ) : (
                            <div className={styles.empty}>Снимки не найдены</div> // Отображаем сообщение об отсутствии данных, если данные еще не загружены
                        )
                    )}
                </div>
            }

            {page === "creation" &&
                <PictureCreation setPage={setPage} item={selectedItem}/>
            }
        </div>
    )
}