// The parts of the Agon's VDP that the demo talks to: bitmaps, sprites, dots and sound.
export const W = 320, H = 240;
const NAT = [0x00,0x20,0x08,0x28,0x02,0x22,0x0A,0x2A,0x15,0x30,0x0C,0x3C,0x03,0x33,0x0F,0x3F,0x01,0x04,0x05,0x06,0x07,0x09,0x0B,0x0D,
  0x0E,0x10,0x11,0x12,0x13,0x14,0x16,0x17,0x18,0x19,0x1A,0x1B,0x1C,0x1D,0x1E,0x1F,0x21,0x23,0x24,0x25,0x26,0x27,0x29,0x2B,
  0x2C,0x2D,0x2E,0x2F,0x31,0x32,0x34,0x35,0x36,0x37,0x38,0x39,0x3A,0x3B,0x3D,0x3E];
const COL = NAT.map(n => 0xC0 | (n >> 4) & 3 | n & 12 | (n & 3) << 4);              // colour number -> aabbggrr
const RGBA = new Uint32Array(256).map((_, v) => (0xFF000000 | ((v >> 4 & 3) * 85) << 16 | ((v >> 2 & 3) * 85) << 8 | (v & 3) * 85) >>> 0);

export class Vdp {
  constructor(sound) {
    this.sound = sound; this.buf = new Map(); this.size = new Map(); this.screen = new Uint8Array(W * H).fill(0xC0); this.pic = new Uint8Array(W * H);
    this.spr = Array.from({ length: 256 }, () => ({ frames: [], f: 0, x: 0, y: 0, vis: false })); this.cur = 0; this.bmp = 0; this.act = 0; this.fg = 0xFF; this.px = this.py = 0; this.noView();
  }
  noView() { this.view = [0, 0, W - 1, H - 1]; }
  blit(dst, id, x0, y0, v) {
    const d = this.buf.get(id), s = this.size.get(id); if (!d || !s) return;
    const [w, h] = s, xa = Math.max(x0, v[0]), xb = Math.min(x0 + w - 1, v[2]), ya = Math.max(y0, v[1]), yb = Math.min(y0 + h - 1, v[3]);
    for (let y = ya; y <= yb; y++) { let p = (y - y0) * w + xa - x0, q = y * W + xa; for (let x = xa; x <= xb; x++, p++, q++) if (d[p] & 0xC0) dst[q] = d[p]; }
  }
  exec(d) {
    let i = 0; const b = () => d[i++], w = () => { const v = d[i] | d[i + 1] << 8; i += 2; return v; }, s = () => w() << 16 >> 16;
    const bad = m => { throw new Error(`VDU ${m} at ${i}: ${Array.from(d.slice(Math.max(0, i - 12), i + 8))}`); };
    while (i < d.length) {
      const c = b();
      if (c >= 32) { this.text?.(c, i, d); continue; }
      switch (c) {
        case 9: case 10: case 12: case 13: break;
        case 17: b(); break;
        case 18: b(); this.fg = COL[b() & 63]; break;
        case 24: { const l = s(), bo = s(), r = s(), t = s(); this.view = [Math.max(0, l), Math.max(0, t), Math.min(W - 1, r), Math.min(H - 1, bo)]; break; }
        case 25: { const k = b(), x = s(), y = s();
          if (k === 69) { if (x >= 0 && x < W && y >= 0 && y < H) this.screen[y * W + x] = this.fg; }
          else if (k === 101) for (let q = Math.min(y, this.py); q <= Math.max(y, this.py); q++) this.screen.fill(this.fg, q * W + Math.min(x, this.px), q * W + Math.max(x, this.px) + 1);
          else if (k === 237) this.blit(this.screen, this.bmp, x, y, this.view); else if (k !== 4) bad("25," + k);
          this.px = x; this.py = y; break; }
        case 26: this.noView(); break;
        case 31: b(); b(); break;
        case 23: { const m = b();
          if (m === 1) b(); else if (m === 27) this.sprite(b(), b, w, s, bad);
          else if (m === 0) { const n = b();
            if (n === 0xFE || n === 0xC0 || n === 0x80) b(); else if (n === 0xF8) { w(); w(); } else if (n === 0x82) ; else if (n === 0x85) this.audio(b(), b(), b, w, bad);
            else if (n === 0xA0) { const id = w(), op = b(); if (op === 0) { const len = w(); this.append(id, d.subarray(i, i + len)); i += len; } else this.buffer(id, op, b, w, bad); }
            else bad("23,0," + n); }
          else bad("23," + m); break; }
        default: bad(c);
      }
    }
  }
  append(id, d) { const o = this.buf.get(id); if (!o) { this.buf.set(id, d.slice()); return; } const n = new Uint8Array(o.length + d.length); n.set(o); n.set(d, o.length); this.buf.set(id, n); }
  buffer(id, op, b, w, bad) {
    if (op === 1) this.exec(this.buf.get(id)); else if (op === 2) this.buf.delete(id); else if (op === 14) ;
    else if (op === 26) { let q; this.buf.delete(id); while ((q = w()) !== 0xFFFF) this.append(id, this.buf.get(q)); }
    else if (op === 24) { if (b() !== 4) bad("reverse"); const n = w(), d = this.buf.get(id); for (let p = 0; p < d.length; p += n) d.subarray(p, p + n).reverse(); }
    else if (op === 5) { const k = b(), o = w(), d = this.buf.get(id); if (k === 2) d[o] = b(); else if (k === 0xE2) { const n = w(), q = w(), qo = w(); d.set(this.buf.get(q).subarray(qo, qo + n), o); } else bad("adjust " + k); }
    else bad("buffer " + op);
  }
  sprite(k, b, w, s, bad) {
    const c = this.spr[this.cur];
    switch (k) {
      case 0x20: this.bmp = w(); break;
      case 0x21: { const x = w(), y = w(); if (b() !== 1) bad("format"); this.size.set(this.bmp, [x, y]); break; }
      case 3: { const x = s(), y = s(); this.blit(this.screen, this.bmp, x, y, this.view); break; }
      case 4: this.cur = b(); break;
      case 5: c.frames = []; c.f = 0; c.vis = false; break;
      case 0x26: c.frames.push(w()); break;
      case 7: this.act = b(); break;
      case 10: c.f = b(); break;
      case 11: c.vis = true; break;
      case 12: c.vis = false; break;
      case 13: c.x = s(); c.y = s(); break;
      case 17: this.act = 0; break;
      case 19: break;
      default: bad("23,27," + k);
    }
  }
  audio(ch, cmd, b, w, bad) {
    const S = this.sound;
    switch (cmd) {
      case 0: { const v = b(), hz = w(), ms = w(); S?.note(ch, v, hz, ms); break; }
      case 2: { const v = b(); S?.volume(ch, v); break; }
      case 4: { const v = b(); S?.wave(ch, v === 8 ? w() : -v); break; }
      case 5: { const k = b(), id = w(); if (k === 2) { const f = b(); S?.sample(id, this.buf.get(id), f); } else if (k === 4) { const f = w(); S?.tune(id, f); } else bad("sample " + k); break; }
      case 6: { if (b() !== 1) bad("envelope"); const a = w(), dc = w(), su = b(), r = w(); S?.envelope(ch, a, dc, su, r); break; }
      case 8: break;
      case 10: S?.reset(ch); break;
      default: bad("audio " + cmd);
    }
  }
  render(out) {
    this.pic.set(this.screen); const full = [0, 0, W - 1, H - 1]; let n = 0;
    for (let i = 0; i < this.act; i++) { const q = this.spr[i]; if (q.vis) { n++; this.blit(this.pic, q.frames[q.f], q.x, q.y, full); } }
    for (let i = 0; i < out.length; i++) out[i] = RGBA[this.pic[i]];
    return n;
  }
}

// Fourteen voices on Web Audio. Samples are signed 8 bit at 16384 Hz and loop while the note lasts, as on the VDP.
export class Sound {
  constructor(ctx) {
    this.ctx = ctx; this.master = ctx.createGain(); this.master.gain.value = 0.32; const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -6; lim.ratio.value = 12; lim.knee.value = 4;
    this.master.connect(lim); lim.connect(ctx.destination); this.smp = new Map(); this.v = Array.from({ length: 32 }, () => ({ wave: -1, env: null, node: null, gain: null })); this.at = 0;
  }
  sample(id, d, fmt) {
    if (!d) return; const a = this.ctx.createBuffer(1, d.length, 16384), o = a.getChannelData(0); for (let i = 0; i < d.length; i++) o[i] = (d[i] << 24 >> 24) / 128;
    this.smp.set(id, { a, base: 0 });
  }
  tune(id, hz) { const s = this.smp.get(id); if (s) s.base = hz; }
  wave(ch, id) { this.v[ch].wave = id; }
  envelope(ch, a, d, s, r) { this.v[ch].env = { a: a / 1000, d: d / 1000, s: s / 127, r: r / 1000 }; }
  stop(v, t) { if (!v.node) return; v.gain.gain.cancelScheduledValues(t); v.gain.gain.setTargetAtTime(0, t, 0.002); try { v.node.stop(t + 0.02); } catch { } v.node = null; }
  reset(ch) { const v = this.v[ch]; this.stop(v, this.when()); v.env = null; v.wave = -1; }
  volume(ch, vol) { const v = this.v[ch]; if (!vol) this.stop(v, this.when()); }
  when() { return Math.max(this.at, this.ctx.currentTime); }
  note(ch, vol, hz, ms) {
    const v = this.v[ch], t = this.when(), len = ms / 1000, c = this.ctx, g = c.createGain(), e = v.env, p = vol / 127; let n; this.stop(v, t);
    if (v.wave >= 0) { const s = this.smp.get(v.wave); if (!s) return; n = c.createBufferSource(); n.buffer = s.a; n.loop = true; if (s.base) n.playbackRate.value = hz / s.base; }
    else { n = c.createOscillator(); n.type = "triangle"; n.frequency.value = hz; }
    const q = g.gain; let end = t + len;
    if (e) { q.setValueAtTime(e.a ? 0 : p, t); if (e.a) q.linearRampToValueAtTime(p, t + e.a); const de = Math.min(len, e.a + e.d), lv = e.d ? p + (p * e.s - p) * Math.max(0, de - e.a) / e.d : p * e.s; if (de > e.a) q.linearRampToValueAtTime(lv, t + de); q.setValueAtTime(lv, end); end += e.r; q.linearRampToValueAtTime(0, end); }
    else { q.setValueAtTime(p, t); q.setValueAtTime(0, end); }
    n.connect(g); g.connect(this.master); n.start(t); n.stop(end + 0.01); n.onended = () => g.disconnect(); v.node = n; v.gain = g;
  }
}
