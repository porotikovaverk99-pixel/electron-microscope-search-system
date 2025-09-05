// src/List/List.jsx
import React, { useState, useEffect, useCallback, useRef } from 'react';
import PropTypes from 'prop-types';
import styles from './List.module.css';
import Pagination from '../Pagination/Pagination.jsx';

const List = ({
  activeTable,
  fetchData,
  filters,
  columns,
  emptyMessage = "Нет данных",
  className = '',
  title = "Список элементов",
  initialPage = 1,
  itemsPerPage = 20,
  searchQuery = '',
  tableHeight = '500px',
  onRowClick,
  type // ✅ Новый проп
}) => {
  const [data, setData] = useState([]);
  const [page, setPage] = useState(initialPage);
  const [totalItems, setTotalItems] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const isLoadingRef = useRef(isLoading);
  useEffect(() => {
    isLoadingRef.current = isLoading;
  }, [isLoading]);

  const loadData = useCallback(async (pageNum = 1) => {
    if (isLoadingRef.current) return;
    try {
      setIsLoading(true);
      setError(null);
      const result = await fetchData(activeTable, filters, pageNum, itemsPerPage, searchQuery);
      if (!result || !Array.isArray(result.data)) {
        throw new Error('Некорректный формат ответа от сервера');
      }
      setData(result.data);
      setTotalItems(result.total || 0);
    } catch (err) {
      setError(err.message);
      console.error('Ошибка загрузки данных:', err);
    } finally {
      setIsLoading(false);
    }
  }, [activeTable, fetchData, itemsPerPage, searchQuery, filters]);

  useEffect(() => {
    loadData(page);
  }, [page, loadData]);

  const totalPages = Math.max(1, Math.ceil(totalItems / itemsPerPage));

  const goToPage = (pageNum) => {
    const newPage = Math.max(1, Math.min(pageNum, totalPages));
    if (newPage !== page) {
      setPage(newPage);
    }
  };

  // Обработка клика по строке
  const handleRowClick = (item) => {
    if (typeof onRowClick === 'function') {
      onRowClick(item);
    }
  };

  return (
    <div className={`${styles.wrapper} ${className} ${type ? styles[`type${type}`] : ''}`}>
      <div className={styles.header}>
        <p>{title}</p>
        <div className={styles.counter}>
          Показано {totalItems === 0 ? 0 : (page - 1) * itemsPerPage + 1}-{Math.min(page * itemsPerPage, totalItems)} из {totalItems} элементов
        </div>
      </div>

      {error && <div className={styles.error}>{error}</div>}

      {!error && data.length === 0 && !isLoading && (
        <div className={styles.empty}>{emptyMessage}</div>
      )}

      {(!error && (data.length > 0 || isLoading)) && (
        <div className={styles.tableContainer} style={{ height: tableHeight }}>
          <table className={styles.table}>
            <thead className={styles.tableHeader}>
              <tr>
                {columns.map((column) => (
                  <th key={column.key}>{column.title}</th>
                ))}
              </tr>
            </thead>
            <tbody className={styles.tableBody}>
              {isLoading && data.length === 0 && (
                <tr>
                  <td colSpan={columns.length} className={styles.loadingRow}>
                    Загрузка...
                  </td>
                </tr>
              )}
              {!error && data.length > 0 && data.map((item) => (
                <tr
                  key={item.id || `row-${Math.random()}`}
                  className={`${styles.row} ${onRowClick ? styles.clickableRow : ''} ${styles[`type${type}`]}`}
                  onClick={onRowClick ? () => handleRowClick(item) : undefined}
                >
                  {columns.map((column) => (
                    <td key={`${item.id}-${column.key}`}>
                      {column.render
                        ? column.render(item[column.key], item)
                        : (item[column.key] !== undefined && item[column.key] !== null ? item[column.key] : '-')}
                    </td>
                  ))}
                </tr>
              ))}
              {isLoading && data.length > 0 && (
                <tr className={styles.loadingOverlayRow}>
                  <td colSpan={columns.length} className={styles.loadingOverlay}>
                    Загрузка...
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {totalItems > 0 && (
        <Pagination
          page={page}
          totalPages={totalPages}
          onPageChange={goToPage}
          disabled={isLoading}
        />
      )}
    </div>
  );
};

List.propTypes = {
  fetchData: PropTypes.func.isRequired,
  columns: PropTypes.arrayOf(
    PropTypes.shape({
      key: PropTypes.string.isRequired,
      title: PropTypes.string.isRequired,
      render: PropTypes.func
    })
  ).isRequired,
  emptyMessage: PropTypes.string,
  className: PropTypes.string,
  title: PropTypes.string,
  initialPage: PropTypes.number,
  itemsPerPage: PropTypes.number,
  searchQuery: PropTypes.string,
  tableHeight: PropTypes.string,
  onRowClick: PropTypes.func,
  type: PropTypes.oneOf([4, 5, 6]) // ✅ Поддержка type 4, 5, 6
};

export default List;