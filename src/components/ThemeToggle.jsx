import React from 'react';
import { useTheme } from '../contexts/ThemeContext';

const ThemeToggle = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <button
      className="theme-toggle"
      onClick={toggleTheme}
      aria-label="Toggle dark/light mode"
    >
      <i className={`fas fa-${theme === 'dark' ? 'sun' : 'moon'}`} id="themeIcon"></i>
    </button>
  );
};

export default ThemeToggle;

