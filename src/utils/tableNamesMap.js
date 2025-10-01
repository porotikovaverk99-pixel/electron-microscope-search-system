// src/utils/tableNamesMap.js

export const tableNamesMap = {
  // Справочники (Reference)
  Position: 'Должности',
  Topic: 'Темы',
  Resin: 'Смола',
  Fixative: 'Фиксаторы',
  List0fWorkerInLaboratory: 'Сотрудники лабораторий',
  ListOfImages: 'Список изображений',
  ParticipantsOfReport: 'Участники отчёта',
  ReportSection: 'Разделы отчётов',
  Report: 'Отчёты',
  Metadata: 'Метаданные',
  ViewingSessions: 'Просмотры блоков',
  ReportSection: 'Разделы отчётов',
  // Другие таблицы (если понадобятся позже)
  Block: 'Блоки',
  Laboratory: 'Лаборатории',
  Worker: 'Сотрудники',
  Images: 'Изображения',
};

export const tableNamesMapOne = {
  // Справочники (Reference)
  Position: 'Должность',
  Topic: 'Тема',
  Resin: 'Смола',
  Fixative: 'Фиксатор',
  List0fWorkerInLaboratory: 'Сотрудник лаборатории',
  ListOfImages: 'Список изображений',
  ParticipantsOfReport: 'Участник отчёта',
  ReportSection: 'Раздел отчёта',
  Report: 'Отчёт',
  Metadata: 'Метаданные',
  ViewingSessions: 'Просмотр блока',
  ReportSection: 'Раздел отчёта',
  // Другие таблицы (если понадобятся позже)
  Block: 'Блок',
  Laboratory: 'Лаборатория',
  Worker: 'Сотрудник',
  Images: 'Изображение',
};

// Обратный маппинг: русский → английский (опционально, но полезен)
export const reverseTableNamesMap = Object.fromEntries(
  Object.entries(tableNamesMap).map(([key, value]) => [value, key])
);