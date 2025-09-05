// App.jsx
import React, { useState, useEffect } from "react";
import './App.css';
import Search from './Search/Search.jsx';
import Report from './Report/Report.jsx';
import Reference from './Reference/Reference.jsx';
import Magazine from './Magazine/Magazine.jsx';
import StartPage from './StartPage/StartPage.jsx';

import { api } from './api';

function App() {

  const [page, setPage] = useState("start");

  return (
  <>
    {page === "start" && <StartPage setPage={setPage}/>}
    {page === "magazine" && <Magazine/>}
    {page === "search" &&
    <Search/>}
    {page === "report" &&
    <Report/>}
    {page === "reference" &&
    <Reference/>}
    </>
  );
}

export default App;