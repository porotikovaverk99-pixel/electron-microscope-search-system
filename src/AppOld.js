// App.jsx
import React, { useState, useEffect } from "react";
import './App.css';
import TopPanel from './TopPanel/TopPanel.jsx';
import NavigationMenu from './NavigationMenu/NavigationMenu.jsx';
import PicturesList from './PicturesList/PicturesList.jsx';
import ReportsList from './ReportsList/ReportsList.jsx';
import EmployeesList from './EmployeesList/EmployeesList.jsx';
import PostsList from './PostsList/PostsList.jsx';
import LaboratoriesList from './LaboratoriesList/LaboratoriesList.jsx';
import ThemesList from './ThemesList/ThemesList.jsx';
import ResinsList from './ResinsList/ResinsList.jsx';
import BlocksList from './BlocksList/BlocksList.jsx';
import RetainersList from './RetainersList/RetainersList.jsx';
import Employees from './UsersList/UsersList.jsx';
import { api } from './api';

function App() {

  const [button, setButton] = useState("Снимки");

  var arr = ["Снимки", "Образцы", "Отчёты", "Учреждения", "Сотрудники"];

  return (
    <div className={"common_block"}>
        <div className={"left_block"}>
      <NavigationMenu  data={arr}
        onChange={(content) => setButton(content)}
        button={button}/>
       </div>

      <div className={"right_block"}>
        {button === "Снимки" && <PicturesList />}
        {button === "Образцы" && <BlocksList />}
        {button === "Сотрудники" && <EmployeesList />}
        {button === "Учреждения" && <LaboratoriesList />}
        {button === "Отчёты" && <ReportsList />}
        {button === "Должности" && <PostsList />}
        {button === "Темы" && <ThemesList />}
        {button === "Смола" && <ResinsList />}
        {button === "Фиксаторы" && <RetainersList />}
      </div>

    </div>
  );
}

export default App;