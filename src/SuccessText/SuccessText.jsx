import React, { useState } from "react";
import styles from "./SuccessText.module.css";

export default function SuccessText({children}) {
  return (
     <p className={styles.text}>{children}</p>
  )
}