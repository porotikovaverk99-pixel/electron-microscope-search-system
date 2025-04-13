import React, { useState } from "react";
import styles from "./EmployeesList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import List from '../List/List.jsx';
import EmployeeCreation from '../EmployeeCreation/EmployeeCreation.jsx';
import { api } from '../api';

export default function PicturesList() {

  const [page, setPage] = useState("list");
  const employeeColumns = [
    { key: 'surname', title: 'Фамилия' },
    { key: 'name', title: 'Имя' },
    { key: 'patronymic', title: 'Отчество' }
  ];

  const [filters, setFilters] = useState([
        { id: 'surname', label: 'Фамилия', value: '' },
        { id: 'name', label: 'Имя', value: '' },
        { id: 'patronymic', label: 'Отчество', value: '' },
    ]);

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
                <Header>Сотрудники</Header>
                <div className={styles.buttons_block}>
                    <Button onClick={createEmployee} content={"Создать"} type={"blue"}/>
                    <Button content={"Найти"} type={"white"}/>
                    <Button onClick={clearAllFilters} content={"Очистить"} type={"white"}/>
                </div>
                <FiltersBlock filters={filters} setFilters={setFilters}/>
                <List
                    fetchData={api.employees.getAll}
                    columns={employeeColumns}
                    onRowClick={(employee) => console.log('Selected:', employee)}
                    emptyMessage="Сотрудники не найдены"
                />
            </div>
        }
        {page === "creation" &&
            <EmployeeCreation setPage={setPage}/>
        }
    </div>
  )
}