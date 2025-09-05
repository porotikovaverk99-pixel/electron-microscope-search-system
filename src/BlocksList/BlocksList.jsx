import React, { useState, useEffect } from "react";
import styles from "./BlocksList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import List from '../List/List.jsx';
import EmployeeCreation from '../EmployeeCreation/EmployeeCreation.jsx';
import { api } from '../api';

export default function BlocksList() {

    const [page, setPage] = useState("list");
    const [blocks, setBlocks] = useState([]);
    const columns = [
        { key: 'id', title: 'Код' },
        { key: 'name_laboratory', title: 'Лаборатория' },
        { key: 'name_topic', title: 'Тема' },
        { key: 'name_resin', title: 'Смола' },
        { key: 'name_fixative', title: 'Фиксатор' },
        { key: 'create_date', title: 'Дата создания' },
        { key: 'describe', title: 'Описание' }
    ];

    const [filters, setFilters] = useState([
        { id: 'theme', label: 'Тема', type: 'select', options: [], value: '' },
        { id: 'resin', label: 'Смола', type: 'select', options: [], value: '' },
        { id: 'retainer', label: 'Фиксатор', type: 'select', options: [], value: '' },
        { id: 'laboratory', label: 'Лаборатория', type: 'select', options: [], value: '' },
    ]);

    const [themes, setThemes] = useState([]);
    const [resins, setResins] = useState([]);
    const [laboratories, setLaboratories] = useState([]);
    const [retainers, setRetainers] = useState([]);
    const [isLoading, setIsLoading] = useState(true); // Состояние загрузки
    const [isDataLoaded, setIsDataLoaded] = useState(false); // Добавляем новое состояние

    useEffect(() => {
    const fetchData = async () => {
        setIsLoading(true);
        try {
            const themesData = await api.themes.getAll();
            const resinsData = await api.resins.getAll();
            const retainersData = await api.retainers.getAll();
            const laboratoriesData = await api.laboratories.getAll();

            // Используем .data для получения массива
            setThemes(themesData.data);
            setResins(resinsData.data);
            setRetainers(retainersData.data);
            setLaboratories(laboratoriesData.data);

            setFilters(prevFilters =>
                prevFilters.map(filter => {
                    switch (filter.id) {
                        case 'theme':
                            return { ...filter, options: themesData.data || [] }; // Добавляем fallback на случай если data undefined
                        case 'resin':
                            return { ...filter, options: resinsData.data || [] };
                        case 'retainer':
                            return { ...filter, options: retainersData.data || [] };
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
        setPage("creation");
    };



    return (
        <div className={styles.page_block}>
            {page === "list" &&
                <div>
                    <Header>Образцы</Header>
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
                               fetchData={api.blocks.getAll}
                               filters={{"id_laboratory": ''}}
                    columns={columns}
                    tableHeight={"450px"}
                    emptyMessage="Образцы не найдены"
                            />
                        ) : (
                            <div className={styles.empty}>Образцы не найдены</div> // Отображаем сообщение об отсутствии данных, если данные еще не загружены
                        )
                    )}
                </div>
            }

            {page === "creation" &&
                <EmployeeCreation setPage={setPage} />
            }
        </div>
    )
}