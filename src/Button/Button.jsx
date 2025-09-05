import React from "react";
import styles from "./Button.module.css";

export default function Button(props) {
  return (
    <button
      onClick={props.onClick}
      className={`${styles.button} ${
        props.type === "blue"
          ? styles.blue
          : props.type === "yellow"
          ? styles.yellow
          : props.type === "green"
          ? styles.green
          : styles.white
      }`}
    >
      {props.content}
    </button>
  );
}