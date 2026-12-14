// Varias capturas con un solo bundle: node stills.mjs ../jobs/<job>/plan.json out/prefijo 30 300 900 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
import path from "path";
const [planPath, prefix, ...frames] = process.argv.slice(2);
const inputProps = JSON.parse(fs.readFileSync(planPath, "utf8"));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), rspack: true });
const composition = await selectComposition({ serveUrl, id: "Reel", inputProps, browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" });
for (const f of frames) {
  await renderStill({ serveUrl, composition, inputProps, frame: Number(f), output: `${prefix}_${f}.png`, browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell", scale: 0.5 });
}
