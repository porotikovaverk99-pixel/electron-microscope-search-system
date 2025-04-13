import React from 'react';
import styles from './NavigationButtons.module.css';

function NavigationButtons({ data, onChange, button }) {

  return (
    <div className={styles.buttons_block}> {}
      {data.map(content => (
        <button
          key={content}
          className={`${styles.button} ${button === content ? styles.active : ''}`}
          onClick={() => onChange(content)}
        >
          {content}
        </button>
      ))}
    </div>
  );
}

export default NavigationButtons;