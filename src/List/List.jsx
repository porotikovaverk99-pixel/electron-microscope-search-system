import React, { useState, useEffect, useRef } from 'react';
import PropTypes from 'prop-types';
import { api } from '../api'; // Импортируем ваш API
import styles from './List.module.css';

const List = ({
  fetchData,
  columns,
  emptyMessage = "Нет данных",
  className = '',
  title = "Список элементов"
}) => {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [contextMenu, setContextMenu] = useState({
    visible: false,
    x: 0,
    y: 0,
    itemId: null
  });
  const listRef = useRef(null);

  // Закрытие контекстного меню при клике вне его
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (listRef.current && !listRef.current.contains(e.target)) {
        setContextMenu({ ...contextMenu, visible: false });
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [contextMenu]);

  const loadData = async () => {
    try {
      setLoading(true);
      const result = await fetchData();
      setData(result);
      setError(null);
    } catch (err) {
      setError(err.message);
      console.error('Ошибка загрузки данных:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [fetchData]);

  const handleContextMenu = (e, itemId) => {
    e.preventDefault();
    setContextMenu({
      visible: true,
      x: e.clientX,
      y: e.clientY,
      itemId
    });
  };

  const handleDelete = async () => {
    if (!contextMenu.itemId) return;

    try {
      // Используем метод delete из вашего API
      await api.employees.delete(contextMenu.itemId);
      await loadData(); // Перезагружаем данные после удаления
      console.log(`Элемент с ID ${contextMenu.itemId} успешно удалён`);
    } catch (err) {
      console.error('Ошибка удаления:', err);
    } finally {
      setContextMenu({ ...contextMenu, visible: false });
    }
  };

  if (loading) {
    return <div className={`${styles.loading} ${className}`}>Загрузка...</div>;
  }

  if (error) {
    return <div className={`${styles.error} ${className}`}>Ошибка: {error}</div>;
  }

  return (
    <div className={`${styles.wrapper} ${className}`} ref={listRef}>
      <div className={styles.header}>
        <div className={styles.counter}>Найдено {data.length} элементов</div>
      </div>

      {data.length === 0 ? (
        <div className={styles.empty}>{emptyMessage}</div>
      ) : (
        <table className={styles.table}>
          <thead>
            <tr>
              {columns.map(column => (
                <th key={column.key}>{column.title}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((item) => (
              <tr
                key={item.id}
                onContextMenu={(e) => handleContextMenu(e, item.id)}
                className={styles.row}
              >
                {columns.map(column => (
                  <td key={`${item.id}-${column.key}`}>
                    {item[column.key] || '-'}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {contextMenu.visible && (
        <div
          className={styles.contextMenu}
          style={{
            position: 'fixed',
            left: contextMenu.x,
            top: contextMenu.y,
            zIndex: 1000
          }}
          onClick={(e) => e.stopPropagation()}
        >
          <div
            className={styles.contextMenuItem}
            onClick={handleDelete}
          >
            Удалить
          </div>
        </div>
      )}
    </div>
  );
};

List.propTypes = {
  fetchData: PropTypes.func.isRequired,
  columns: PropTypes.arrayOf(
    PropTypes.shape({
      key: PropTypes.string.isRequired,
      title: PropTypes.string.isRequired
    })
  ).isRequired,
  emptyMessage: PropTypes.string,
  className: PropTypes.string,
  title: PropTypes.string
};

export default List;