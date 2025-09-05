import React, { useState, useEffect } from "react";
import styles from "./ReportsList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import List from '../List/List.jsx';
import EmployeeCreation from '../EmployeeCreation/EmployeeCreation.jsx';
import { api } from '../api';

export default function ReportsList() {

    const [page, setPage] = useState("list");
    const [blocks, setBlocks] = useState([]);
    const columns = [
        { key: 'id', title: 'Код' },
        { key: 'name', title: 'Наименование' },
        { key: 'create_date', title: 'Дата создания' },
        { key: 'name_laboratory', title: 'Учреждение' }
    ];

    const [filters, setFilters] = useState([
        { id: 'laboratory', label: 'Лаборатория', type: 'select', options: [], value: '' }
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
        setPage("creation");
    };



    return (
        <div className={styles.page_block}>
            {page === "list" &&
                <div>
                    <Header>Отчёты</Header>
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
                               fetchData={api.reports.getAll}
                               filters={{"id_laboratory": ''}}
                    columns={columns}
                    tableHeight={"450px"}
                    emptyMessage="Отчёты не найдены"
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