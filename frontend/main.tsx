import React from "react";
import ReactDOM from "react-dom/client";
import * as ModA from "./AOCO-Console";
import * as ModB from "./ReviewConsole";

const pickComponent = (mod: any, name: string) =>
  mod.default ||
  mod[name] ||
  Object.values(mod).find((v) => typeof v === "function");

const AOCOConsole = pickComponent(ModA, "AOCOConsole") as React.ComponentType;
const ReviewConsole = pickComponent(ModB, "ReviewConsole") as React.ComponentType;

function App() {
  return (
    <div>
      {AOCOConsole ? <AOCOConsole /> : null}
      {ReviewConsole ? <ReviewConsole /> : null}
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
