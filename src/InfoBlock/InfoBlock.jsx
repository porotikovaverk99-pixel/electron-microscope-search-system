import React, { useState } from "react";
import styles from "./InfoBlock.module.css";

export default function InfoBlock({children}) {
  return (
    <div className={styles.info_block}>
        {children}
    </div>
  )
}