// Runs the browser build without a browser: node web/test.mjs [pictures] [percent] [quick]. Any unknown chip command or stray text is an error.
import fs from "node:fs"; import { Vdp, W, H } from "./dist/vdp.js";
const D = new URL(process.env.DIST ?? "./dist/", import.meta.url), N = +(process.argv[2] ?? 30000), P = +(process.argv[3] ?? 0), Q = +(process.argv[4] ?? 1), H0 = [null]; let mem, chunk = [], q = [], x;
const cat = () => { const b = Buffer.concat(chunk); chunk = []; return new Uint8Array(b); };
const env = { out(p, n) { chunk.push(Buffer.from(new Uint8Array(mem.buffer, p, n).slice())); }, vblank() { q.push(cat()); }, random: () => 4711,
  open(p) { const m = new Uint8Array(mem.buffer); let s = ""; while (m[p]) s += String.fromCharCode(m[p++]); s = s.split("/").pop(); const f = new URL(s, D); return fs.existsSync(f) ? H0.push({ d: fs.readFileSync(f), at: 0 }) - 1 : 0; },
  read(h, p, n) { const f = H0[h], d = f.d.subarray(f.at, f.at + n); new Uint8Array(mem.buffer).set(d, p); f.at += d.length; return d.length; } };
x = (await WebAssembly.instantiate(fs.readFileSync(new URL("xmas.wasm", D)), { env, wasi_snapshot_preview1: new Proxy({}, { get: () => () => 0 }) })).instance.exports; mem = x.memory; x._initialize?.();
const notes = {}, v = new Vdp({ note(c) { notes[c] = (notes[c] ?? 0) + 1; }, volume() {}, wave() {}, sample() {}, tune() {}, envelope() {}, reset() {} }), px = new Uint32Array(W * H);
v.text = (c, i, d) => { if (started) { stray++; if (stray < 6) console.log("Zeichen", c, "Bild", n, "Schnee", x.snow_percent(), Array.from(d.slice(Math.max(0, i - 16), i + 6)).join(" ")); } };
let started = false, stray = 0, n = 0, max = 0, t = performance.now(); console.log("start", x.start(Q, P)); while (q.length) v.exec(q.shift()); v.exec(cat()); started = true;
if (process.argv[6] === "knoepfe") {                       // every button at eight busy moments: how long until its scene has run for 30 pictures?
  const run = () => { x.step(); while (q.length) v.exec(q.shift()); v.exec(cat()); }; let bad = 0;
  for (const [k, name] of [[" ", "Weihnachtsmann"], ["1", "Bescherung"], ["t", "Zug"], ["b", "Schneeballschlacht"], ["y", "Yeti"], ["u", "UFO"], ["z", "Zauberer"], ["q", "Glühwein"], ["o", "Feuerwerk"]]) {
    const w = []; for (let r = 0; r < 8; r++) { for (let i = 0; i < 370; i++) run(); x.key(k.charCodeAt(0)); let i = 0; while (x.playing(k.charCodeAt(0)) < 30 && i < 6000) { run(); i++; } if (i >= 6000) bad++; w.push((i / 60).toFixed(1)); }
    console.log(name.padEnd(20), "Sekunden bis zur Szene:", w.join(" ")); }
  process.exit(bad || stray ? 1 : 0);
}
const shot = f => { v.render(px); fs.writeFileSync(f, Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`), Buffer.from(Array.from(px).flatMap(c => [c & 255, c >> 8 & 255, c >> 16 & 255]))])); };
if (process.env.SHOTS) { const [dir, ...at] = process.env.SHOTS.split(","); let i = 0; for (const a of at) { while (i < +a) { x.step(); while (q.length) v.exec(q.shift()); v.exec(cat()); i++; } shot(`${dir}/s${a}.ppm`); } console.log("fremdeZeichen", stray); process.exit(stray ? 1 : 0); }
let last = -1; for (; n < N; n++) { x.step(); while (q.length) v.exec(q.shift()); v.exec(cat()); if (n % 200 === 0) max = Math.max(max, v.render(px)); const s = x.snow_percent(); if (s < last) console.log("Neustart bei Bild", n); last = s; }
console.log({ bilder: n, fremdeZeichen: stray, schnee: x.snow_percent(), maxSprites: max, ms: Math.round(performance.now() - t), notes });
if (process.argv[5]) { v.render(px); fs.writeFileSync(process.argv[5], Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`), Buffer.from(Array.from(px).flatMap(c => [c & 255, c >> 8 & 255, c >> 16 & 255]))])); }
process.exit(stray ? 1 : 0);
