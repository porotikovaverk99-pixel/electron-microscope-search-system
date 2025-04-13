import React, { useState } from "react";
import styles from "./ContentBlockLine.module.css";

export default function ContentBlockLine({header, content}) {
  return (
    <div className={styles.content_block}>
        <p className={styles.header}>{header}</p>
        <hr className={styles.hr}></hr>
        <p className={styles.content}>{content}</p>
    </div>
  )
}