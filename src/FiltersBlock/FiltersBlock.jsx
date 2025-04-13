import React, { useState } from "react";
import styles from "./FiltersBlock.module.css";
import Header from '../Header/Header.jsx';
import Button from '../Button/Button.jsx';
import Input from '../Input/Input.jsx';

export default function FiltersBlock({ filters, setFilters, onClearFilters }) {
    const [isOpen, setIsOpen] = useState(false); // Восстановленное состояние isOpen

    const handleFilterChange = (id, value) => {
        setFilters(prevFilters =>
            prevFilters.map(filter =>
                filter.id === id ? { ...filter, value: value } : filter
            )
        );
    };

    const countFilters = () => {
        return filters.filter(filter => filter.value !== '').length;
    };

    return (
        <div className={styles.filters_block}>
            <div className={styles.content}>
            <div className={styles.top_block}>
                <p>Фильтры</p>
                <div className={styles.number_block}>
                    <p className={styles.number}>{countFilters()}</p>
                </div>
                <button onClick={() => setIsOpen(!isOpen)} className={styles.open_close_btn}>{isOpen ? "Скрыть" : "Раскрыть"}</button>
            </div>
            {isOpen && (
                <div className={styles.filters}>
                    {filters.map(filter => (
                        <div key={filter.id} className={styles.inputWrapper}> {/* Обертка с классом */}
                            <Input
                                header={filter.label}
                                value={filter.value}
                                onChange={(event) => handleFilterChange(filter.id, event.target.value)}
                            />
                        </div>
                    ))}
                </div>
            )}
            </div>
        </div>
    );
}