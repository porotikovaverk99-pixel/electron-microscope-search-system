// src/FiltersBlock/FiltersBlock.jsx
import React, { useState } from "react";
import styles from "./FiltersBlock.module.css";
import Input from "../Input/Input.jsx";
import MultiSelectModal from "../MultiSelectModal/MultiSelectModal.jsx";
import CustomDatePicker from "../CustomDatePicker/CustomDatePicker.jsx";

export default function FiltersBlock({ filters, setFilters, type }) {
  const [isOpen, setIsOpen] = useState(false);
  const [activeModal, setActiveModal] = useState(null);

  const countFilters = () => {
    return filters.filter(filter => {
      if (filter.type === 'select') return Array.isArray(filter.value) && filter.value.length > 0;
      if (filter.valueFrom !== undefined || filter.valueTo !== undefined) return Boolean(filter.valueFrom || filter.valueTo);
      return filter.value !== '' && filter.value !== 0 && filter.value !== null && filter.value !== undefined;
    }).length;
  };

  const filtersWrapperStyle = {
    display: 'flex',
    flexWrap: 'wrap',
    justifyContent: 'flex-start',
  };

  const filterStyle = {
    width: '33.33%',
    padding: '5px',
    boxSizing: 'border-box',
  };

  const visibleFilters = filters.filter(filter =>
    !filter.id.endsWith('_name') && filter.type !== 'date' && filter.type !== 'select'
  );

  const dateFilters = filters.filter(filter => filter.type === 'date');
  const selectFilters = filters.filter(filter => filter.type === 'select');

  return (
    <div className={`${styles.filters_block} ${styles["filters_block" + type]}`}>
      <div className={styles.content}>
        <div className={styles.top_block}>
          <p>Фильтры</p>
          <div className={styles.number_block}>
            <p className={styles.number}>{countFilters()}</p>
          </div>
          <button onClick={() => setIsOpen(!isOpen)} className={styles.open_close_btn}>
            {isOpen ? "Скрыть" : "Раскрыть"}
          </button>
        </div>

        {isOpen && (
          <div className={styles.filters} style={filtersWrapperStyle}>
            {visibleFilters.map(filter => (
              <div key={filter.id} className={styles.inputWrapper} style={filterStyle}>
                <Input
                  header={filter.label}
                  value={filter.value}
                  onChange={(e) => setFilters(filter.id, e.target.value)}
                  type={filter.type}
                  styleType={type} // ✅ Новый проп — для стилей
                />
              </div>
            ))}

            {/* Объединённые фильтры "дата от" и "дата до" */}
            {dateFilters.map(filter => (
              <div key={filter.id} className={styles.inputWrapper} style={filterStyle}>
                <div className={styles.dateRangeFilter}>
                  <div className={styles.dateRangeInputs}>
                    <div className={styles.dateRangeItem}>
                      <Input
                        header={filter.label + " от"}
                        value={filter.valueFrom || ''}
                        onChange={(e) => setFilters(`${filter.id}_from`, e.target.value)}
                        type="date"
                        styleType={type} // ✅ Передаём тип
                      />
                    </div>
                    <div className={styles.dateRangeItem}>
                      <Input
                        header={filter.label + " до"}
                        value={filter.valueTo || ''}
                        onChange={(e) => setFilters(`${filter.id}_to`, e.target.value)}
                        type="date"
                        styleType={type} // ✅ Передаём тип
                      />
                    </div>
                  </div>
                </div>
              </div>
            ))}

            {selectFilters.map(filter => {
              const tableName = filter.tableName;
              return (
                <div key={filter.id} className={styles.inputWrapper} style={filterStyle}>
                  <Input
                    header={filter.label}
                    value={filter.value?.length > 0 ? `${filter.value.length} выбрано` : ""}
                    placeholder="Выберите..."
                    onClick={() => tableName && setActiveModal(filter.id)}
                    readOnly
                    styleType={type} // ✅ Передаём стиль
                  />
                  {tableName && (
                    <MultiSelectModal
                      isOpen={activeModal === filter.id}
                      onClose={() => setActiveModal(null)}
                      selected={filter.value || []}
                      title={`Выберите ${filter.label}`}
                      tableName={tableName}
                      onApply={(selectedIds) => setFilters(filter.id, selectedIds)}
                      type={type}
                    />
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}