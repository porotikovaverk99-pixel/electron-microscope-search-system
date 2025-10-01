import React, { useState } from "react";
import styles from "./InfoBlock.module.css";

export default function InfoBlock({children, type}) {
  return (
    <div className={`${styles.info_block} ${styles["info_block" + type]}`}>
        {children}
    </div>
  )
}