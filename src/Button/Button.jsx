import React, { useState } from "react";
import styles from "./Button.module.css";

export default function Button(props) {
  return (
     <button onClick={props.onClick} className={`${styles.button} ${props.type === "blue" ? styles.blue : styles.white}`}>{props.content}</button>
  )
}