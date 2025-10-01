// src/Reference/Reference.jsx
import React, { useState, useEffect } from "react";
import styles from "./Report.module.css";
import TopPanel from '../TopPanel/TopPanel.jsx';
import NavigationMenu from '../NavigationMenu/NavigationMenu.jsx';
import ListForm from '../ListForm/ListForm.jsx';
import NewReport from "../NewReport/NewReport.jsx";

export default function Report({ setPage }) {


  return (
    <div>
      <TopPanel type={5} setPage={setPage} />
      <div className={styles.common_block1}>
        <NewReport/>
      </div>
    </div>
  );
}