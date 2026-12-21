import "@fontsource/andika/400.css";
import "@fontsource/andika/700.css";
import "./styles.css";
import { App } from "./app";

new App(document.getElementById("app")!);

// Offline: cache everything after the first visit (only on https / localhost).
if ("serviceWorker" in navigator && location.protocol !== "file:" && !import.meta.env.DEV) {
  addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {}));
}
