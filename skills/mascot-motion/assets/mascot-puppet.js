/*! mascot-puppet, MIT, https://github.com/espinajc2004-max/mascot-skills */
/**
 * <mascot-puppet>: a rendered mascot that is alive on a page. No dependencies, works in any framework.
 *
 *   <script type="module" src="/mascot-puppet.js"></script>
 *   <mascot-puppet src="/mascots/duck.json">
 *     <img src="/mascots/duck-still.webp" width="720" height="706" alt="Itik, a duck with a magnifying glass" />
 *   </mascot-puppet>
 *
 * The <img> is what everybody gets first: before the script, without it, and for good when somebody wants less motion
 * or saves data. The puppet takes its place, pixel for pixel, once its one picture is there.
 *
 * Attributes   src       the rig that publish.py wrote; its picture lies next to it
 *              mood      calm, happy, wow... any that was rendered
 *              look      "pointer" (default) or "off"
 *              idle      acts it may do by itself, "wave,nod"; "off" for none; everything it can do without it
 *              enter     "pop", "drop" or "peek", the first time it is seen
 * Methods      play(act) a promise that ends with the act; lookAt(x, y | element | null); talk(ms)
 * Events       mascot-ready, and mascot-act with the name of it in detail
 *
 * It is one skin: arms, tail and ears are not pieces that turn, they are the body itself, bent like a plush toy (one draw
 * of about 1500 triangles, only when something bends). All the rest is transforms, that the browser plays without the
 * page, so nothing is laid out or painted again. Off screen, or in a tab that nobody sees, all of it stands still.
 *
 * After a change, make the small one again:
 * npx esbuild mascot-puppet.js --minify --format=esm --target=es2022 --outfile=mascot-puppet.min.js
 */

const EASE = {
  soft: "cubic-bezier(.45,.05,.4,1)",
  up: "cubic-bezier(.2,.7,.4,1)",
  down: "cubic-bezier(.6,0,.8,.6)",
  snap: "cubic-bezier(.3,1.5,.5,1)",
};

const CSS = `
:host{display:inline-block;position:relative;contain:layout style;touch-action:manipulation}
:host([hidden]){display:none}
::slotted(img){display:block;width:100%;height:auto}
:host([data-ready]) ::slotted(img){visibility:hidden}
.stage{position:absolute;inset:0;visibility:hidden;-webkit-user-select:none;user-select:none}
:host([data-ready]) .stage{visibility:visible}
.stage.clip{clip-path:inset(-60% -30% 0)}
.bone{position:absolute;inset:0;pointer-events:none}
.cut,canvas{position:absolute;background-repeat:no-repeat}
.whole{animation:breathe 2.6s ease-in-out infinite alternate}
:host([data-floats]) .whole{animation:float 3.1s ease-in-out infinite alternate}
.lean{rotate:calc(var(--gx,0)*2deg)}
.body{animation:sway 3.7s ease-in-out infinite alternate}
.gaze{translate:calc(var(--gx,0)*1.7%) calc(var(--gy,0)*1.3%)}
.hang{animation:hang 2.3s ease-in-out infinite alternate}
.tip{animation:tip 3.1s ease-in-out infinite alternate}
.limb{position:absolute;width:0;height:0}
.eye,.mouth{transition:scale .08s}
:host([data-blink]) .eye{scale:1 .07}
:host(:not([data-live])) *{animation-play-state:paused!important}
@keyframes breathe{to{transform:scale(1.018,.972)}}
@keyframes float{from{transform:translateY(1.4%) scale(1.012,.986)}to{transform:translateY(-3.4%) scale(.992,1.012)}}
@keyframes sway{from{transform:rotate(-1.3deg) skewX(1deg)}to{transform:rotate(1.3deg) skewX(-1deg)}}
@keyframes hang{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}
@keyframes tip{from{transform:rotate(-1.4deg)}to{transform:rotate(1.4deg)}}
`;

/** Faces whose eyes are shut. */
const SHUT = new Set(["happy", "sleepy"]);
/** How the parts move when nobody asks. */
const HABIT = { hat: "tip", bag: "hang", prop: "tip" };
/** And how limbs do: how far in degrees, and how long there and back in ms. */
const SWING = { arm: [2.6, 4600], tail: [8, 1300], ear: [1.6, 5200], leg: [0, 1] };

/* ---- the skin that bends ---------------------------------------------------- */

const VERT = `#version 300 es
in vec2 p;in vec4 w;uniform vec4 a,box,uv;uniform vec2 pin[4];uniform float k;out vec2 t;
void main(){vec2 q=p,s=vec2(1.,k);for(int i=0;i<4;i++){float r=w[i]*a[i];vec2 d=(q-pin[i])*s;q=pin[i]+vec2(d.x*cos(r)-d.y*sin(r),d.x*sin(r)+d.y*cos(r))/s;}
t=uv.xy+p*uv.zw;vec2 g=(q-box.xy)/(box.zw-box.xy);gl_Position=vec4(g.x*2.-1.,1.-g.y*2.,0.,1.);}`;
const FRAG = `#version 300 es
precision mediump float;in vec2 t;uniform sampler2D s;uniform vec4 rect;out vec4 c;
void main(){if(any(lessThan(t,rect.xy))||any(greaterThan(t,rect.zw)))discard;c=texture(s,t,-.7);}`;

/** One WebGL canvas that nobody sees draws for all mascots of the page; each of them gets a copy. */
let studio;
const openStudio = () => {
  if (studio !== undefined) return studio;
  const gl = document.createElement("canvas").getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, powerPreference: "low-power" });
  if (!gl) return (studio = null);
  const prog = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]]) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, text);
    gl.compileShader(sh);
    gl.attachShader(prog, sh);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return (studio = null);
  gl.useProgram(prog);
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const at = Object.fromEntries(["a", "box", "uv", "pin", "k", "rect"].map((n) => [n, gl.getUniformLocation(prog, n)]));
  // The graphics card can be taken away at any time. Then everything is made again for the next draw.
  gl.canvas.addEventListener("webglcontextlost", () => (studio = undefined), { once: true });
  return (studio = { gl, at, p: gl.getAttribLocation(prog, "p"), w: gl.getAttribLocation(prog, "w"), skins: new Map() });
};

/** A rig on the graphics card: its picture, its grid and how much every point of that goes along with every limb. */
const skinOf = (rig, part) => {
  const st = openStudio();
  if (!st) return null;
  const known = st.skins.get(part);
  if (known) return known;
  const { gl } = st;
  const { grid: [nx, ny], box, limbs } = part.bend;
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, rig.picture);
  gl.generateMipmap(gl.TEXTURE_2D);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  const points = new Float32Array(nx * ny * 6);
  for (let j = 0, n = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++, n++) {
      points[n * 6] = box[0] + ((box[2] - box[0]) * i) / (nx - 1);
      points[n * 6 + 1] = box[1] + ((box[3] - box[1]) * j) / (ny - 1);
      limbs.slice(0, 4).forEach((l, c) => (points[n * 6 + 2 + c] = parseInt(l.w[n], 36) / 35));
    }
  }
  const order = new Uint16Array((nx - 1) * (ny - 1) * 6);
  for (let j = 0, n = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++, n += 6) order.set([0, 1, nx, 1, nx + 1, nx].map((o) => j * nx + i + o), n);
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, points, gl.STATIC_DRAW);
  gl.enableVertexAttribArray(st.p);
  gl.vertexAttribPointer(st.p, 2, gl.FLOAT, false, 24, 0);
  gl.enableVertexAttribArray(st.w);
  gl.vertexAttribPointer(st.w, 4, gl.FLOAT, false, 24, 8);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, order, gl.STATIC_DRAW);
  const skin = { tex, vao, many: order.length };
  st.skins.set(part, skin);
  return skin;
};

/** Draws a body with its limbs turned by `turns` (radians) into a canvas of the page. */
const drawSkin = (rig, part, turns, canvas) => {
  const skin = skinOf(rig, part);
  if (!skin) return false;
  const { gl, at } = studio;
  const { width: w, height: h } = canvas;
  if (gl.canvas.width < w) gl.canvas.width = w;
  if (gl.canvas.height < h) gl.canvas.height = h;
  const [sx, sy, cw, ch, x, y] = part.cut;
  const [fw, fh] = rig.frame;
  const [sw, sh] = rig.sheet;
  const { box, limbs } = part.bend;
  gl.viewport(0, 0, w, h);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.bindTexture(gl.TEXTURE_2D, skin.tex);
  gl.bindVertexArray(skin.vao);
  gl.uniform4f(at.a, ...[0, 1, 2, 3].map((i) => turns[i] ?? 0));
  gl.uniform2fv(at.pin, [0, 1, 2, 3].flatMap((i) => limbs[i]?.pin ?? [0, 0]));
  gl.uniform4f(at.box, ...box);
  gl.uniform1f(at.k, fh / fw);
  gl.uniform4f(at.uv, (sx - x) / sw, (sy - y) / sh, fw / sw, fh / sh);
  gl.uniform4f(at.rect, (sx + 0.5) / sw, (sy + 0.5) / sh, (sx + cw - 0.5) / sw, (sy + ch - 0.5) / sh);
  gl.drawElements(gl.TRIANGLES, skin.many, gl.UNSIGNED_SHORT, 0);
  const page = canvas.getContext("2d");
  page.clearRect(0, 0, w, h);
  page.drawImage(gl.canvas, 0, gl.canvas.height - h, w, h, 0, 0, w, h);
  return true;
};

/* ---- acts ----------------------------------------------------------------
   An act says where bones are, `at` ms after its start: `turn` in degrees, `x` and `y` in % of the mascot, `size` as
   [wide, high], and `then` how it goes on from there. "whole" is all of it, from the ground up; "body", "face" and the
   parts of the rig are the others. What a mascot does not have is left out, so every act works for every mascot.     */

const turns = (...keys) => keys.map(([at, turn]) => ({ at, turn }));

/** It ducks, jumps and lands softly: long in the air, wide on the ground. */
const jump = (high, from = 0) => [
  { at: from + 180, size: [1.1, 0.83], then: "up" },
  { at: from + 480, y: -high, size: [0.93, 1.09], then: "down" },
  { at: from + 740, y: 0, size: [1.11, 0.84], then: "up" },
  { at: from + 930, y: -high * 0.24, size: [0.98, 1.04], then: "down" },
  { at: from + 1100, y: 0, size: [1.05, 0.94] },
  { at: from + 1300, y: 0, size: [1, 1] },
];
const jelly = (from, much = 1) => [1, -0.85, 0.65, -0.45, 0.25, 0].map((k, i) => ({ at: from + i * 130, size: [1 + 0.07 * k * much, 1 - 0.07 * k * much] }));

const ACTS = {
  wave: (m) => ({
    ms: 2100,
    mood: "happy",
    bones: {
      [m.arm]: turns([280, m.aim(m.arm, 58)], [540, m.aim(m.arm, 26)], [800, m.aim(m.arm, 60)], [1060, m.aim(m.arm, 26)], [1320, m.aim(m.arm, 58)], [1600, m.aim(m.arm, 40)], [1950, 0]),
      ...(!m.has(m.arm) && { hat: [{ at: 240, y: 1 }, { at: 520, y: -9, x: 2, turn: 14 }, { at: 1150, y: -9, x: 2, turn: 10 }, { at: 1450, y: 0.6 }, { at: 1650, y: 0 }] }),
      body: turns([280, -4], [1000, -5], [1600, -2], [2000, 0]),
      whole: [{ at: 260, size: [1.04, 0.95], then: "snap" }, { at: 560, size: [0.99, 1.02] }, { at: 900, size: [1, 1] }],
    },
  }),
  jump: (m) => ({
    ms: 1450,
    mood: "happy",
    bones: {
      whole: jump(15),
      hat: [{ at: 180, y: 1.4, then: "up" }, { at: 620, y: -9, turn: -7, then: "down" }, { at: 980, y: 1, turn: 2 }, { at: 1250, y: 0 }],
      ...m.arms((a) => turns([180, m.aim(a, -24)], [480, m.aim(a, 62)], [760, m.aim(a, 10)], [1200, 0])),
      tail: turns([180, 12], [480, -22], [760, 16], [1100, 0]),
    },
  }),
  cheer: (m) => ({
    ms: 2300,
    mood: "happy",
    bones: {
      whole: [...jump(13).slice(0, 3), ...jump(13, 740).slice(1)],
      hat: [{ at: 480, y: -5 }, { at: 760, y: 0.8 }, { at: 1240, y: -5 }, { at: 1520, y: 0.8 }, { at: 1750, y: 0 }],
      ...m.arms((a) => turns([240, m.aim(a, 60)], [480, m.aim(a, 44)], [760, m.aim(a, 64)], [1220, m.aim(a, 42)], [1500, m.aim(a, 62)], [1800, m.aim(a, 50)], [2200, 0])),
    },
  }),
  dance: (m) => {
    const steps = [0, 1, 2, 3, 4, 5, 6, 7];
    const side = (i) => (i % 2 ? 1 : -1);
    return {
      ms: 3500,
      mood: "happy",
      bones: {
        whole: [...steps.flatMap((i) => [{ at: 200 + i * 380, size: [1.05, 0.93], then: "up" }, { at: 390 + i * 380, y: -2.4, size: [0.985, 1.025], then: "down" }]), { at: 3300, size: [1, 1] }],
        body: [...steps.map((i) => ({ at: 200 + i * 380, turn: side(i) * 7, x: side(i) * 1.6 })), { at: 3300, turn: 0 }],
        ...m.arms((a, s) => [...steps.map((i) => ({ at: 200 + i * 380, turn: m.aim(a, side(i) * s > 0 ? 56 : -20) })), { at: 3300, turn: 0 }]),
        ...m.each("hat", "prop", "tail", (n) => (n === "tail" ? [...steps.map((i) => ({ at: 260 + i * 380, turn: side(i) * -16 })), { at: 3340, turn: 0 }] : [...steps.map((i) => ({ at: 280 + i * 380, turn: side(i) * -3, y: 0.7 })), { at: 3340, turn: 0 }])),
      },
    };
  },
  nod: () => ({
    ms: 1300,
    bones: {
      face: [{ at: 200, y: 2.4 }, { at: 420, y: -0.8 }, { at: 640, y: 2 }, { at: 860, y: 0 }],
      hat: turns([220, 4], [440, -1], [660, 3], [900, 0]),
      whole: [{ at: 200, size: [1.025, 0.965] }, { at: 420, size: [1, 1.005] }, { at: 640, size: [1.02, 0.97] }, { at: 900, size: [1, 1] }],
    },
  }),
  shake: () => ({ ms: 1300, bones: { face: [{ at: 160, x: -2.6 }, { at: 400, x: 2.6 }, { at: 640, x: -2.2 }, { at: 860, x: 0 }], body: turns([160, -3], [400, 3.5], [640, -3], [900, 0]) } }),
  wobble: () => ({ ms: 1200, mood: "happy", bones: { whole: jelly(150), body: turns([170, -3], [430, 3], [690, -2], [950, 0]) } }),
  tip: () => ({
    ms: 2000,
    mood: "happy",
    needs: "hat",
    bones: {
      hat: [{ at: 200, y: 1, then: "up" }, { at: 520, y: -10, x: 3, turn: 16 }, { at: 1100, y: -9, x: 3, turn: 11 }, { at: 1420, y: 0.8, turn: -3 }, { at: 1620, y: 0 }],
      body: turns([200, -2], [560, 6], [1100, 5], [1450, -2], [1750, 0]),
      whole: [{ at: 560, size: [1.04, 0.94] }, { at: 1100, size: [1.03, 0.95], then: "snap" }, { at: 1500, size: [1, 1] }],
    },
  }),
  look: () => ({ ms: 2600, bones: { face: [{ at: 300, x: -3 }, { at: 1000, x: -3 }, { at: 1350, x: 3.2, y: -0.6 }, { at: 2050, x: 3.2, y: -0.6 }, { at: 2400, x: 0 }], body: turns([340, -3], [1000, -3], [1400, 3.5], [2050, 3.5], [2450, 0]) } }),
};

/** For the first time that it is seen. `from` is where it is before. */
const ENTRANCES = {
  pop: { from: { scale: "0" }, ms: 760, whole: [{ at: 0, size: [0, 0], then: "up" }, { at: 300, size: [1.1, 1.14] }, { at: 460, size: [1.05, 0.92] }, { at: 620, size: [0.99, 1.02] }, { at: 760, size: [1, 1] }] },
  drop: { from: { translate: "0 -140%" }, ms: 1050, whole: [{ at: 0, y: -140, size: [0.94, 1.08], then: "down" }, { at: 430, y: 0, size: [1.16, 0.78], then: "up" }, { at: 640, y: -5, size: [0.97, 1.05], then: "down" }, { at: 810, y: 0, size: [1.05, 0.94] }, { at: 1050, y: 0, size: [1, 1] }] },
  peek: { from: { translate: "0 100%" }, ms: 1500, clip: true, whole: [{ at: 0, y: 100, then: "up" }, { at: 420, y: 62 }, { at: 960, y: 60, then: "snap" }, { at: 1300, y: 0, size: [0.98, 1.03] }, { at: 1500, y: 0, size: [1, 1] }] },
};

/* ---- one pointer and one clock for all of them ---------------------------- */

const awake = new Set();
let raf = 0;
let last = 0;
const frame = (now) => {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  let moving = false;
  for (const m of awake) moving = [m._turnEyes(dt), m._bend(now)].some(Boolean) || moving;
  raf = moving ? requestAnimationFrame(frame) : 0;
};
const wake = () => {
  if (raf) return;
  last = performance.now();
  raf = requestAnimationFrame(frame);
};
const onPoint = (e) => {
  // A finger that moves is scrolling.
  if (e.type === "pointermove" && e.pointerType !== "mouse") return;
  for (const m of awake) m._sees(e.clientX, e.clientY);
  wake();
};
const listen = (on) => ["pointermove", "pointerdown"].forEach((t) => window[`${on ? "add" : "remove"}EventListener`](t, onPoint, { passive: true }));

const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches || Boolean(navigator.connection?.saveData);
const clamp = (n) => Math.max(-1, Math.min(1, n));
const rigs = new Map();
const pc = (n) => `${+(n * 100).toFixed(3)}%`;

class MascotPuppet extends (globalThis.HTMLElement ?? class {}) {
  static observedAttributes = ["mood", "src"];

  /** All acts by name. */
  static acts = ACTS;

  /** One more, for all of them: MascotPuppet.act("bow", () => ({ ms, mood, bones })). */
  static act(name, make) {
    ACTS[name] = make;
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML = `<style>${CSS}</style><slot></slot><div class="stage" aria-hidden="true"></div>`;
    this._stage = this.shadowRoot.querySelector(".stage");
    this._bones = new Map();
    this._playing = [];
    this._timers = new Set();
    this._eyes = { x: 0, y: 0, tx: 0, ty: 0 };
    this._pointed = 0;
  }

  connectedCallback() {
    if (still()) return;
    // Nothing is fetched before it is nearly there, and nothing runs once it is gone.
    this._near = new IntersectionObserver(([e]) => e.isIntersecting && this._load(), { rootMargin: "300px" });
    this._near.observe(this);
    this._seen = new IntersectionObserver(([e]) => ((this._inView = e.isIntersecting), this._rouse()), { threshold: 0.05 });
    this._seen.observe(this);
    this._onHide = () => this._rouse();
    document.addEventListener("visibilitychange", this._onHide);
    this._sized = new ResizeObserver(() => this._rig && this._size());
    this._sized.observe(this);
  }

  disconnectedCallback() {
    this._near?.disconnect();
    this._seen?.disconnect();
    this._sized?.disconnect();
    document.removeEventListener("visibilitychange", this._onHide);
    this._inView = false;
    this._rouse();
  }

  attributeChangedCallback(name, was, is) {
    if (was === is || !this._rig) return;
    if (name === "mood") this._wear(is || "calm");
    else {
      this._rig = null;
      this._load();
    }
  }

  get mood() {
    return this.getAttribute("mood") || "calm";
  }
  set mood(m) {
    this.setAttribute("mood", m);
  }

  /* ---- putting it together ------------------------------------------------ */

  async _load() {
    const src = this.getAttribute("src");
    if (this._rig || !src || this._loading === src) return;
    this._loading = src;
    this._near?.disconnect();
    const url = new URL(src, document.baseURI);
    if (!rigs.has(url.href)) {
      rigs.set(
        url.href,
        (async () => {
          const r = await fetch(url);
          if (!r.ok) throw new Error(`${url} says ${r.status}`);
          const rig = await r.json();
          rig.url = new URL(rig.src, url).href;
          const picture = new Image();
          picture.src = rig.url;
          await picture.decode();
          rig.picture = picture;
          return rig;
        })(),
      );
    }
    let rig;
    try {
      rig = await rigs.get(url.href);
    } catch (e) {
      // The still picture simply stays.
      rigs.delete(url.href);
      console.warn("mascot-puppet:", e.message);
      return;
    }
    if (this._loading !== src) return;
    this._rig = rig;
    this._build();
    this._ready();
  }

  _cut(el, [sx, sy, w, h, x, y], [fw, fh] = this._rig.frame) {
    const [sw, sh] = this._rig.sheet;
    Object.assign(el.style, {
      left: pc(x / fw),
      top: pc(y / fh),
      width: pc(w / fw),
      height: pc(h / fh),
      backgroundSize: `${pc(sw / w)} ${pc(sh / h)}`,
      backgroundPosition: `${pc(sx / Math.max(1, sw - w))} ${pc(sy / Math.max(1, sh - h))}`,
    });
  }

  _build() {
    const { parts, face, ground, url } = this._rig;
    const make = (cls, name) => {
      const el = document.createElement("div");
      el.className = cls;
      if (name) this._bones.set(name, el);
      return el;
    };
    const skin = (cut, cls = "cut") => {
      const el = make(cls);
      el.style.backgroundImage = `url("${url}")`;
      this._cut(el, cut);
      return el;
    };
    this._bones.clear();
    // Who has no feet hangs in the air and goes up and down.
    this.toggleAttribute("data-floats", Boolean(this._rig.floats));
    this._pieces = {};
    this._canvas = this._limbs = null;
    const whole = make("bone whole", "whole");
    whole.style.transformOrigin = `50% ${ground}%`;
    const grow = (p) => {
      const kind = p.name.replace(/-.*/, "");
      const el = make(`bone ${p.on ? (HABIT[kind] ?? "") : "body"}`, p.name);
      el.style.transformOrigin = `${p.pin[0]}% ${p.pin[1]}%`;
      if (p.on) el.style.animationDelay = `${-(this._bones.size * 0.61) % 3}s`;
      const kids = parts.filter((q) => q.on === p.name);
      el.append(...kids.filter((q) => q.under).map(grow), p.bend ? this._skin(p, make, skin) : skin(p.cut));
      if (face?.on === p.name) {
        const f = make("bone face", "face");
        const gaze = f.appendChild(make("bone gaze"));
        for (const [which, moods] of Object.entries(face.pieces)) {
          const piece = skin(moods[this.mood] ?? moods.calm ?? Object.values(moods)[0], `cut ${which === "mouth" ? "mouth" : "eye"}`);
          this._pieces[which] = { el: piece, moods };
          gaze.append(piece);
        }
        el.append(f);
      }
      el.append(...kids.filter((q) => !q.under).map(grow));
      return el;
    };
    // Where it looks has bones of its own, so that an act never has to know about it.
    const lean = whole.appendChild(make("bone lean"));
    lean.style.transformOrigin = whole.style.transformOrigin;
    lean.append(...parts.filter((p) => !p.on).map(grow));
    this._stage.replaceChildren(whole);
    this._limbs?.forEach((l) => (l.holds = this._bones.get(parts.find((p) => p.with === l.name)?.name)));
  }

  /** A body whose limbs bend. Each limb is an empty bone that acts can turn; the skin follows it. */
  _skin(part, make, plain) {
    this._limbs = part.bend.limbs.slice(0, 4).map((l, i) => {
      const [far, long] = SWING[l.name.replace(/-.*/, "")] ?? [0, 1];
      return { ...l, el: make("limb", l.name), far, long, from: i * 1.9 };
    });
    this._limbed = part;
    this._drawn = null;
    const bones = this._limbs.map((l) => l.el);
    if (!openStudio()) return Object.assign(document.createElement("div"), { style: "position:absolute;inset:0" }).appendChild(plain(part.cut)).parentElement;
    const [x0, y0, x1, y1] = part.bend.box;
    const canvas = (this._canvas = document.createElement("canvas"));
    Object.assign(canvas.style, { left: pc(x0), top: pc(y0), width: pc(x1 - x0), height: pc(y1 - y0) });
    const all = document.createDocumentFragment();
    all.append(...bones, canvas);
    return all;
  }

  /** Sharp enough for the size that it has here, and not sharper. */
  _size() {
    if (!this._canvas) return;
    const [x0, y0, x1, y1] = this._limbed.bend.box;
    const [fw, fh] = this._rig.frame;
    const px = Math.min(fw, Math.max(1, this.clientWidth) * Math.min(3, devicePixelRatio || 1));
    const [w, h] = [(x1 - x0) * px, (((y1 - y0) * fh) / fw) * px].map(Math.round);
    if (this._canvas.width === w && this._canvas.height === h) return;
    Object.assign(this._canvas, { width: w, height: h });
    this._drawn = null;
    this._bend(performance.now(), true);
  }

  /** Turns the limbs to where the acts want them, and a little by themselves. Without an act twenty times a second is plenty. */
  _bend(now, must = false) {
    if (!this._canvas) return false;
    if (!must && !this._busy && now - (this._bent ?? 0) < 46) return true;
    this._bent = now;
    const turns = this._limbs.map(({ el, far, long, from }) => {
      const act = this._busy ? parseFloat(getComputedStyle(el).rotate) || 0 : 0;
      return Math.max(-84, Math.min(84, act + far * Math.sin((now / long) * 2 * Math.PI + from)));
    });
    if (must || !this._drawn || turns.some((t, i) => Math.abs(t - this._drawn[i]) > 0.07)) {
      this._drawn = turns;
      drawSkin(this._rig, this._limbed, turns.map((t) => (t * Math.PI) / 180), this._canvas);
      // What a hand holds goes where the hand goes.
      this._limbs.forEach((l, i) => l.holds && (l.holds.style.rotate = `${turns[i].toFixed(2)}deg`));
    }
    return this._limbs.some((l) => l.far > 0);
  }

  _ready() {
    this._size();
    const img = this.querySelector("img");
    if (!img) this.style.aspectRatio ||= this._rig.frame.join("/");
    if (!this.hasAttribute("role")) this.setAttribute("role", "img");
    if (!this.hasAttribute("aria-label") && img?.alt) this.setAttribute("aria-label", img.alt);
    if (!this.hasAttribute("aria-label")) this.setAttribute("aria-hidden", "true");
    const enter = ENTRANCES[this.getAttribute("enter")];
    if (enter && !this._entered) Object.assign(this._bones.get("whole").style, enter.from);
    this.dataset.ready = "";
    this.dispatchEvent(new CustomEvent("mascot-ready", { bubbles: true }));
    this._rouse();
  }

  /* ---- awake and asleep --------------------------------------------------- */

  _rouse() {
    const live = Boolean(this._rig && this._inView && !document.hidden);
    if (live === this._live) return;
    this._live = live;
    this.toggleAttribute("data-live", live);
    if (!live) {
      awake.delete(this);
      if (!awake.size) listen(false);
      this._timers.forEach(clearTimeout);
      this._timers.clear();
      delete this.dataset.blink;
      return;
    }
    if (!awake.size) listen(true);
    awake.add(this);
    const enter = !this._entered && ENTRANCES[this.getAttribute("enter")];
    this._entered = true;
    if (enter) this._enter(enter);
    const idle = this.getAttribute("idle");
    const blink = () => {
      // Eyes that are shut already do not blink.
      if (!SHUT.has(this._mood)) this.dataset.blink = "";
      this._later(() => delete this.dataset.blink, 150);
      this._later(blink, 1700 + Math.random() * 3200);
    };
    const glance = () => {
      if (performance.now() - this._pointed > 3500) {
        const away = Math.random() < 0.55;
        this._to(away ? (Math.random() * 2 - 1) * 0.9 : 0, away ? (Math.random() * 2 - 1) * 0.6 : 0);
      }
      this._later(glance, 1900 + Math.random() * 2600);
    };
    const act = () => {
      const may = idle ? idle.split(",").map((s) => s.trim()) : ["wave", "nod", "wobble", "look", "tip"];
      const next = may.filter((n) => n !== this._did && this.can(n));
      if (next.length && !this._busy) this.play(next[Math.floor(Math.random() * next.length)]);
      this._later(act, 4200 + Math.random() * 4200);
    };
    this._later(blink, 900);
    this._later(glance, 1600);
    if (idle !== "off") this._later(act, enter ? 2600 : 1800);
    wake();
  }

  _later(fn, ms) {
    const id = setTimeout(() => (this._timers.delete(id), fn()), ms);
    this._timers.add(id);
  }

  _enter({ ms, whole, clip }) {
    const el = this._bones.get("whole");
    this._stage.classList.toggle("clip", Boolean(clip));
    Object.assign(el.style, { scale: "", translate: "" });
    this._busy = true;
    el.animate(this._keys(whole, ms), { duration: ms }).finished.then(
      () => ((this._busy = false), this._stage.classList.remove("clip")),
      () => (this._busy = false),
    );
  }

  /* ---- where it looks ------------------------------------------------------ */

  _to(x, y) {
    Object.assign(this._eyes, { tx: clamp(x), ty: clamp(y) });
    wake();
  }
  _sees(px, py) {
    if (this.getAttribute("look") === "off" || this._held) return;
    this._pointed = performance.now();
    const b = this.getBoundingClientRect();
    this._eyes.tx = clamp((px - b.left - b.width / 2) / (innerWidth * 0.42));
    this._eyes.ty = clamp((py - b.top - b.height * 0.42) / (innerHeight * 0.5));
  }
  _turnEyes(dt) {
    const e = this._eyes;
    const [dx, dy] = [e.tx - e.x, e.ty - e.y];
    if (Math.abs(dx) + Math.abs(dy) < 0.008) return false;
    const k = 1 - Math.exp(-11 * dt);
    e.x += dx * k;
    e.y += dy * k;
    const { style } = this._bones.get("whole");
    style.setProperty("--gx", e.x.toFixed(3));
    style.setProperty("--gy", e.y.toFixed(3));
    return true;
  }

  /** Looks at a place in the window or at an element, and keeps looking there; without anything it lets go. */
  lookAt(x, y) {
    if (!this._rig) return;
    this._held = false;
    if (x == null) return this._to(0, 0);
    if (x instanceof Element) {
      const b = x.getBoundingClientRect();
      [x, y] = [b.left + b.width / 2, b.top + b.height / 2];
    }
    this._sees(x, y);
    this._held = true;
    wake();
  }

  /* ---- what it does --------------------------------------------------------- */

  /** What an act is told about this mascot. */
  get _self() {
    const has = (n) => this._bones.has(n);
    const arms = ["arm-left", "arm-right"].filter(has);
    return {
      has,
      /** The one to wave with: the right one, unless its hand is full. */
      arm: ["arm-right", "arm-left"].filter(has).sort((a, b) => has(`${a}-holds`) - has(`${b}-holds`))[0] ?? "arm-right",
      arms: (fn) => Object.fromEntries(arms.map((a) => [a, fn(a, a === "arm-right" ? 1 : -1)])),
      each: (...names) => {
        const fn = names.pop();
        return Object.fromEntries(names.filter(has).map((n) => [n, fn(n)]));
      },
      /** How far an arm turns to point `deg` above the horizontal, whichever way it was rendered. */
      aim: (name, deg) => {
        const l = this._limbs?.find((q) => q.name === name);
        if (!l) return 0;
        const k = this._rig.frame[1] / this._rig.frame[0];
        const s = name.endsWith("right") ? 1 : -1;
        const now = (Math.atan2((l.pin[1] - l.tip[1]) * k, s * (l.tip[0] - l.pin[0])) * 180) / Math.PI;
        // Never the long way round.
        return s * (((now - deg + 540) % 360) - 180);
      },
    };
  }

  can(name) {
    if (!this._rig || !ACTS[name]) return false;
    const { needs } = ACTS[name](this._self);
    return !needs || this._bones.has(needs);
  }

  _keys(keys, ms, from) {
    const moves = keys.some((k) => k.x || k.y) || (from && from.translate !== "0px");
    const grows = keys.some((k) => k.size) || (from && from.scale !== "1");
    const pose = (offset, then, rotate, translate, scale) => ({ offset, easing: EASE[then] ?? then, rotate, ...(moves && { translate }), ...(grows && { scale }) });
    const out = keys.map(({ at, turn = 0, x = 0, y = 0, size = [1, 1], then = "soft" }) => pose(Math.min(1, at / ms), then, `${turn}deg`, `${x}% ${y}%`, size.join(" ")));
    if (keys[0].at > 0) out.unshift(pose(0, "soft", from?.rotate ?? "0deg", from?.translate ?? "0 0", from?.scale ?? "1"));
    if (keys.at(-1).at < ms) out.push(pose(1, "soft", "0deg", "0 0", "1"));
    return out;
  }

  /** Has it do something. In the middle of something else it goes on from where it is, or with `now: false` does not. */
  async play(name, { now = true } = {}) {
    if (!ACTS[name]) throw new Error(`mascot-puppet: there is no act "${name}"; there are ${Object.keys(ACTS).join(", ")}`);
    if (!this._live || !this.can(name) || (this._busy && !now)) return false;
    const act = ACTS[name](this._self);
    // Where everything is, before any of it is touched.
    const from = new Map();
    for (const [bone, el] of this._bones) {
      if (this._busy && this._playing.some((a) => a.effect.target === el)) {
        const { rotate, translate, scale } = getComputedStyle(el);
        from.set(bone, { rotate: rotate === "none" ? "0deg" : rotate, translate: translate === "none" ? "0px" : translate, scale: scale === "none" ? "1" : scale });
      }
    }
    this._playing.forEach((a) => a.cancel());
    this._busy = true;
    this._did = name;
    this.dispatchEvent(new CustomEvent("mascot-act", { bubbles: true, detail: name }));
    for (const [bone, pose] of from) {
      if (!act.bones[bone]) this._bones.get(bone).animate([pose, { rotate: "0deg", translate: "0 0", scale: "1" }], { duration: 260, easing: EASE.up });
    }
    const mine = (this._playing = Object.entries(act.bones).flatMap(([bone, keys]) => {
      const el = this._bones.get(bone);
      return el ? [el.animate(this._keys(keys, act.ms, from.get(bone)), { duration: act.ms })] : [];
    }));
    this._wear(act.mood ?? this.mood);
    const done = await Promise.all(mine.map((a) => a.finished)).then(
      () => true,
      () => false,
    );
    if (this._playing === mine) {
      this._busy = false;
      this._wear(this.mood);
    }
    return done;
  }

  /** Another face. The eyes shut, and when they open they are the other ones. */
  _wear(mood) {
    if (this._mood === mood) return;
    this._mood = mood;
    for (const [which, { el, moods }] of Object.entries(this._pieces ?? {})) {
      const cut = moods[mood] ?? moods.calm ?? Object.values(moods)[0];
      el.animate([{ scale: "1 1" }, { scale: which === "mouth" ? "1.1 .3" : "1.1 .06", offset: 0.36 }, { scale: ".96 1.1", offset: 0.68 }, { scale: "1 1" }], { duration: 300, easing: "ease-in-out" });
      setTimeout(() => this._mood === mood && this._cut(el, cut), 108);
    }
  }

  /** Moves its mouth as if it speaks, for `ms`. */
  talk(ms = 1600) {
    const end = performance.now() + ms;
    const { mouth } = this._pieces ?? {};
    if (!mouth || !this._live) return;
    let open = false;
    const flap = () => {
      open = !open && performance.now() < end;
      this._cut(mouth.el, (open ? mouth.moods.happy : mouth.moods[this.mood]) ?? mouth.moods.calm);
      if (open || performance.now() < end) this._later(flap, 85 + Math.random() * 95);
    };
    flap();
  }
}

if (globalThis.customElements && !customElements.get("mascot-puppet")) customElements.define("mascot-puppet", MascotPuppet);

export { MascotPuppet };
