import React, { useState } from "react";
import styles from "./PicturesList.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import FiltersBlock from '../FiltersBlock/FiltersBlock.jsx';
import PictureCreation from '../PictureCreation/PictureCreation.jsx';

export default function PicturesList() {

  const [page, setPage] = useState("list");

  const [filters, setFilters] = useState([
        { id: 'name', label: 'Наименование', value: '' },
        { id: 'code', label: 'Код', value: '' },
        { id: 'path', label: 'Путь', value: '' },
        // Добавьте другие фильтры здесь
    ]);

    const clearAllFilters = () => {
        setFilters(prevFilters =>
            prevFilters.map(filter => ({ ...filter, value: '' }))
        );
    };

    const createPicture = () => {
        setPage("creation");
    };

  return (
    <div className={styles.page_block}>
        {page === "list" &&
            <div>
                <Header>Снимки</Header>
                <div className={styles.buttons_block}>
                    <Button onClick={createPicture} content={"Создать"} type={"blue"}/>
                    <Button content={"Найти"} type={"white"}/>
                    <Button onClick={clearAllFilters} content={"Очистить"} type={"white"}/>
                </div>
                <FiltersBlock filters={filters} setFilters={setFilters}/>
            </div>
        }
        {page === "creation" &&
            <PictureCreation setPage={setPage}/>
        }
    </div>
  )
}