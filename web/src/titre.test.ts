import { expect, test } from "vitest";
import { TITRE } from "./titre";

test("le titre de l'application est celui du jalon 0", () => {
  expect(TITRE).toBe("France2027 — J0");
});
