import React, { useState, useEffect } from 'react';
import './Calendar.css';

const arrOfMonths = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"];
const arrOfWeekDays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];

const Calendar = () => {
  const [currentYear, setCurrentYear] = useState(new Date().getFullYear());
  const [currentMonth, setCurrentMonth] = useState(new Date().getMonth() + 1);
  const [selectedDay, setSelectedDay] = useState(null);

  const getDaysInMonth = (year, month) => {
    return new Date(year, month, 0).getDate();
  };

  const isDateEqualToday = (year, month, day) => {
    const today = new Date();
    return (
      today.getFullYear() === year &&
      today.getMonth() + 1 === month &&
      today.getDate() === day
    );
  };

  const handleDayClick = (day) => {
    setSelectedDay(day);
  };

  const handlePrevMonth = () => {
    if (currentMonth === 1) {
      setCurrentMonth(12);
      setCurrentYear(currentYear - 1);
    } else {
      setCurrentMonth(currentMonth - 1);
    }
  };

  const handleNextMonth = () => {
    if (currentMonth === 12) {
      setCurrentMonth(1);
      setCurrentYear(currentYear + 1);
    } else {
      setCurrentMonth(currentMonth + 1);
    }
  };

  useEffect(() => {
    const calendarContent = document.querySelector('.calendar-content');
    if (!calendarContent) return;

    calendarContent.innerHTML = '';

    const daysInMonth = getDaysInMonth(currentYear, currentMonth);
    const firstDayOfMonth = new Date(currentYear, currentMonth - 1, 1).getDay();

    // Days from the previous month
    const prevMonth = currentMonth === 1 ? 12 : currentMonth - 1;
    const prevYear = currentMonth === 1 ? currentYear - 1 : currentYear;
    const daysInPrevMonth = getDaysInMonth(prevYear, prevMonth);
    let dayCount = daysInPrevMonth - (firstDayOfMonth + 6) % 7 + 1;

    for (let i = 0; i < (firstDayOfMonth + 6) % 7; i++) {
      const dayElement = document.createElement('div');
      dayElement.classList.add('day', 'blank');
      dayElement.textContent = dayCount;
      calendarContent.appendChild(dayElement);
      dayCount++;
    }

    for (let day = 1; day <= daysInMonth; day++) {
      const dayElement = document.createElement('div');
      dayElement.classList.add('day');
      dayElement.textContent = day;

      if (isDateEqualToday(currentYear, currentMonth, day)) {
        dayElement.classList.add('today');
      }

      if (selectedDay === day) {
        dayElement.classList.add('selected');
      }

      dayElement.addEventListener('click', () => handleDayClick(day));
      calendarContent.appendChild(dayElement);
    }

    let dayNumber = 1;
    for (let i = 0; i < 42 - ((firstDayOfMonth + 6) % 7) - daysInMonth; i++) {
      const dayElement = document.createElement('div');
      dayElement.classList.add('day', 'blank');
      dayElement.textContent = dayNumber;
      calendarContent.appendChild(dayElement);
      dayNumber++;
    }
  }, [currentYear, currentMonth, selectedDay]);

  return (
    <div className="calendar-container">
      <div className="calendar-header">
        <h1 className="period-name">{`${arrOfMonths[currentMonth - 1]} ${currentYear}`}</h1>
        <i className="icon-chevron-left" onClick={handlePrevMonth}></i>
        <i className="icon-chevron-right" onClick={handleNextMonth}></i>
      </div>
      <div className="calendar-content"></div>
    </div>
  );
};

export default Calendar;