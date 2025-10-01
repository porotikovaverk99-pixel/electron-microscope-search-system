// src/App.jsx
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';

// Импортируем страницы
import StartPage from './StartPage/StartPage';
import Magazine from './Magazine/Magazine';
import Search from './Search/Search';
import Report from './Report/Report';
import Reference from './Reference/Reference';
import Settings from './Settings/Settings';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          {/* Главная страница */}
          <Route path="/" element={<StartPage />} />

          {/* Остальные страницы */}
          <Route path="/magazine" element={<Magazine />} />
          <Route path="/search" element={<Search />} />
          <Route path="/report" element={<Report />} />
          <Route path="/reference" element={<Reference />} />
          <Route path="/settings" element={<Settings />} />

          {/* Опционально: редирект с несуществующих путей */}
          <Route path="*" element={<StartPage />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;