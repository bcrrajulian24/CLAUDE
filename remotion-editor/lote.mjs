// Lote con un solo bundle (variaciones, jobs/trials).
//   node lote.mjs bundle
//   node lote.mjs stills <salida_dir> <escala> plan1.json:0,2.5,8 plan2.json:... (segundos)
//   node lote.mjs audio <salida_dir> <concurrencia> plan1.json ... (sólo el sonido, .wav)
//   node lote.mjs video <salida_dir> <concurrencia> plan1.json plan2.json ...
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import fs from "fs";
import path from "path";
const BIN = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const [mode, outDir, n, ...plans] = process.argv.slice(2);
const DIR = process.env.BUNDLE ?? "/tmp/bundle";
if (mode === "bundle") {
  await bundle({ entryPoint: path.resolve("src/index.ts"), rspack: true, outDir: DIR, symlinkPublicDir: true });
  process.exit(0);
}
fs.mkdirSync(outDir, { recursive: true });
const browser = await openBrowser("chrome", { browserExecutable: BIN });
const base = { serveUrl: DIR, browserExecutable: BIN, puppeteerInstance: browser };
for (const a of plans) {
  const [f, secs] = a.split(":");
  const inputProps = JSON.parse(fs.readFileSync(f, "utf8"));
  const name = path.basename(f, ".json");
  const composition = await selectComposition({ ...base, id: "Reel", inputProps });
  const t0 = Date.now();
  if (mode === "stills") {
    for (const s of secs.split(",")) {
      const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(s) * composition.fps));
      await renderStill({ ...base, composition, inputProps, frame, imageFormat: "jpeg", output: `${outDir}/${name}_${String(frame).padStart(5, "0")}.jpg`, scale: Number(n) });
    }
  } else if (mode === "audio") {
    await renderMedia({ ...base, composition, inputProps, codec: "wav", concurrency: Number(n), outputLocation: `${outDir}/${name}.wav` });
  } else {
    await renderMedia({ ...base, composition, inputProps, codec: "h264", crf: 18, x264Preset: "veryfast", concurrency: Number(n), imageFormat: "jpeg", jpegQuality: 90, outputLocation: `${outDir}/${name}.mp4` });
  }
  console.log(name, ((Date.now() - t0) / 1000).toFixed(0) + "s", composition.durationInFrames);
}
process.exit(0);
