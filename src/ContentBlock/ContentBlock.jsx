import React, { useState } from "react";
import styles from "./ContentBlock.module.css";

export default function ContentBlock({header, content}) {
  return (
    <div className={styles.content_block}>
        <p className={styles.header}>{header}</p>
        <div className={styles.div_content}>
            <p className={styles.content}>{content}</p>
        </div>
    </div>
  )
}