// HighlightText.jsx
import React from 'react';

export const HighlightText = ({ text = '', search = '' }) => {
  if (!search || !text) return text;

  const regex = new RegExp(`(${search})`, 'gi');
  const parts = text.split(regex);

  return (
    <>
      {parts.map((part, i) =>
        regex.test(part) ? (
          <span
            key={i}
            style={{
              backgroundColor: '#E2F1FF'
            }}
          >
            {part}
          </span>
        ) : (
          part
        )
      )}
    </>
  );
};