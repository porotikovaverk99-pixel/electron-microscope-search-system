import React, { useState, useEffect } from "react";
import styles from "./LaboratoriesList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import List from '../List/List.jsx';
import EmployeeCreation from '../EmployeeCreation/EmployeeCreation.jsx';
import { api } from '../api';

export default function LaboratoriesList() {

  const [page, setPage] = useState("list");
  const columns = [
    { key: 'name', title: 'Имя' },
    { key: 'name_head_laboratory', title: 'Заведующий' }
  ];

  const [filters, setFilters] = useState([
        { id: 'post', label: 'Должность', type: 'select', options: [], value: '' }
    ]);

    const [posts, setPosts] = useState([]);
    const [isLoading, setIsLoading] = useState(true); // Состояние загрузки
    const [isDataLoaded, setIsDataLoaded] = useState(false); // Добавляем новое состояние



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
                <Header>Учреждения</Header>
                <div className={styles.buttons_block}>
                    <Button onClick={createEmployee} content={"Создать"} type={"blue"}/>
                    <Button content={"Найти"} type={"white"}/>
                    <Button onClick={clearAllFilters} content={"Очистить"} type={"white"}/>
                </div>
                <FiltersBlock filters={filters} setFilters={setFilters}/>
                <div className={styles.list}>
                <List
                    fetchData={api.laboratories.getAll}
                    columns={columns}
                    tableHeight={"450px"}
                    emptyMessage="Учреждения не найдены"
                />
                </div>
            </div>
        }

        {page === "creation" &&
            <EmployeeCreation setPage={setPage}/>
        }
    </div>
  )
}