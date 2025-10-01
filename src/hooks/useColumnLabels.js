// src/hooks/useColumnLabels.js
import { useMemo } from 'react';

/**
 * Хук для преобразования колонок списка из ключей (например, "id_block")
 * в человеко-читаемые русские заголовки на основе данных из TableComments.
 *
 * Особенность: для колонок вида "name_xxx_name" ищет перевод по "name_xxx".
 *
 * @param {Array} columns — массив объектов { key: string, title: string }
 * @param {Array} tableComments — массив объектов { column_name: string, comment: string }
 * @returns {Array} — новый массив колонок с переведёнными title
 */
const useColumnLabels = (columns, tableComments) => {
  return useMemo(() => {
    if (!tableComments || !Array.isArray(tableComments)) return columns;

    // Создаём маппинг: column_name -> comment
    const commentMap = {};
    tableComments.forEach(item => {
      if (item.column_name && item.comment) {
        commentMap[item.column_name] = item.comment;
      }
    });

    return columns.map(column => {
      let finalTitle = column.title;

      // Если ключ заканчивается на "_name", ищем перевод по базовому имени (без _name)
      if (column.key.endsWith('_name')) {
        const baseKey = column.key.slice(0, -5); // "name_topic_name" → "name_topic"
        if (commentMap[baseKey]) {
          finalTitle = commentMap[baseKey]; // ✅ ищет "name_topic"
        } else {
          // Fallback: убираем "name_" и заменяем _ на пробелы
          finalTitle = baseKey.replace(/^name_/, '').replace(/_/g, ' ');
          // Пример: "name_fixative" → "fixative"
        }
      } else {
        // Для обычных колонок — используем перевод, если есть
        if (commentMap[column.key]) {
          finalTitle = commentMap[column.key];
        }
        // Иначе остаётся исходный title
      }

      if (finalTitle == "id") {finalTitle = "КОД"}

      return {
        ...column,
        title: finalTitle.toLowerCase(),
      };
    });
  }, [columns, tableComments]);
};

export default useColumnLabels;