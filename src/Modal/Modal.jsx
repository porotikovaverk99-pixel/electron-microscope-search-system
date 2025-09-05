import React, { useRef, useEffect } from 'react';
import styles from './Modal.module.css';

function Modal({ isOpen, onClose, children }) {
  const modalContentRef = useRef(null); // Создаем useRef для контента модального окна

  useEffect(() => {
    if (!isOpen) return; // Ничего не делаем, если модальное окно закрыто

    const handleClickOutside = (event) => {
      if (modalContentRef.current && !modalContentRef.current.contains(event.target)) {
        // Клик был вне контента модального окна
        onClose();
      }
    };

    // Добавляем слушатель события при открытии модального окна
    document.addEventListener('mousedown', handleClickOutside); // Используем mousedown, а не click

    // Убираем слушатель события при закрытии модального окна или при размонтировании компонента
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isOpen, onClose]);

  if (!isOpen) {
    return null;
  }

  return (
    <div className={styles.modal}>
      <div className={styles.modalContent} ref={modalContentRef}> {/* Добавляем ref */}
        <span className={styles.close} onClick={onClose}>&times;</span>
        {children}
      </div>
    </div>
  );
}

export default Modal;