import { signal } from "@preact/signals";
import { render } from "preact";
import { TITRE } from "./titre";

const titre = signal(TITRE);

function App() {
  return (
    <main>
      <h1>{titre}</h1>
    </main>
  );
}

const racine = document.getElementById("app");
if (racine) render(<App />, racine);
