import React, { useState } from "react";
import styles from "./Header.module.css";

export default function Header({children}) {
  return (
     <p className={styles.header}>{children}</p>
  )
}