import "@fontsource/andika/400.css";
import "@fontsource/andika/700.css";
import "./styles.css";
import { App } from "./app";

new App(document.getElementById("app")!);

// Offline: cache everything after the first visit (only on https / localhost).
if ("serviceWorker" in navigator && location.protocol !== "file:" && !import.meta.env.DEV) {
  // ...but only after today's voice has arrived, so that the big download never delays an answer
  let started = false;
  const register = () => {
    if (started) return;
    started = true;
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  };
  addEventListener("voice-ready", register);
  addEventListener("load", () => setTimeout(register, navigator.serviceWorker.controller ? 3000 : 90000));
}
