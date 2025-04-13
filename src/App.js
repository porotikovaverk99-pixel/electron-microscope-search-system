// App.jsx
import React, { useState, useEffect } from "react";
import './App.css';
import TopPanel from './TopPanel/TopPanel.jsx';
import NavigationMenu from './NavigationMenu/NavigationMenu.jsx';
import PicturesList from './PicturesList/PicturesList.jsx';
import EmployeesList from './EmployeesList/EmployeesList.jsx';
import Employees from './UsersList/UsersList.jsx';
import { api } from './api';

function App() {

  const [button, setButton] = useState("Снимки");

  var arr = ["Снимки", "Образцы", "Отчёты", "Лаборатории", "Сотрудники"];

  return (
    <div className={"common_block"}>
        <div className={"left_block"}>
      <NavigationMenu  data={arr}
        onChange={(content) => setButton(content)}
        button={button}/>
       </div>

      <div className={"right_block"}>
        {button === "Снимки" && <PicturesList />}
        {button === "Сотрудники" && <EmployeesList />}
      </div>

    </div>
  );
}

export default App;