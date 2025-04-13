// Tabs.jsx
import React from 'react';
import styles from './Tabs.module.css';

function Tabs({ data, onChange, tab, isLoggedIn }) { // Add isLoggedIn prop
  // Conditionally add "БД" to the data array if isLoggedIn is true
  const tabsData = isLoggedIn ? [...data, "БД"] : data;

  return (
    <div className={styles.tabs_block}> {/* Changed class name */}
      {tabsData.map(content => (
        <button
          key={content}  // Add a key prop
          className={`${styles.tab} ${tab === content ? styles.active : ''}`}
          onClick={() => onChange(content)}
        >
          {content}
        </button>
      ))}
    </div>
  );
}

export default Tabs;