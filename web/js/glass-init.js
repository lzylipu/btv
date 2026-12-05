import { LiquidGlass } from "./liquidglass.js";


// ─────────────────────────────────────────────────────────────────────────────
// 液态玻璃播放器外壳：WebGL 折射层画材质，DOM 只负责排版。
// 与 sms_forwarding / jav-subtitle 同一套库（web/js/liquidglass.js）。
//
// 这个项目和那些 WebUI 不一样：背景不是静态壁纸，而是逐帧变的 <video>。
// 库本身把 VIDEO 子节点当媒体源画（_drawMediaFitted 会 drawImage 当前帧），
// 所以要做的是在控制栏可见时按固定帧率把透镜标脏，隐藏时彻底停掉——
// 静止画面不耗 GPU，播放时 24fps 已经足够让折射跟着画面动。
// ─────────────────────────────────────────────────────────────────────────────

(function () {
  const root = document.getElementById("lgRoot");
  const video = document.getElementById("player");
  if (!root || !video) return;

  const EL = {
    bar: document.getElementById("lgBar"),
  };

  // ── 材质参数 ────────────────────────────────────────────────────────────────
  // 视频底是动的、对比大，折射太强会晃眼，所以 refraction 只给 1.4；
  // zRadius 是斜面宽度：底部控制条 84 高，34 才"边缘在弯、中间是平的"。
  const CFG = {
    // 亮度给负值：视频底明亮色块多，玻璃采样要压暗一点白字才立得住
    bar: { cornerRadius: 26, blurAmount: 0.22, zRadius: 26, refraction: 5.5, tintStrength: 0.12, saturation: 0,
           chromAberration: 0.22, edgeHighlight: 0.40, specular: 0.42, brightness: -0.62,
           shadowOpacity: 0, shadowSpread: 18 },
  };
  for (const k in EL) if (EL[k]) EL[k].dataset.config = JSON.stringify(CFG[k]);

  const layers = Object.values(EL).filter(Boolean);

  // ── 定位：把 DOM 里控制元素的矩形搬给透镜 ──────────────────────────────────
  const rectOf = (el, pad) => {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) return null;
    const p = pad || 0;
    return { x: r.left - p, y: r.top - p, w: r.width + p * 2, h: r.height + p * 2 };
  };

  function place(el, r) {
    if (!el) return;
    if (!r) { el.style.opacity = "0"; return; }
    el.style.opacity = "";
    el.style.left = r.x + "px";
    el.style.top = r.y + "px";
    el.style.width = r.w + "px";
    el.style.height = r.h + "px";
  }

  const controlsEl = document.getElementById("controls");
  const visible = () => !!(controlsEl && controlsEl.classList.contains("show"));

  function sync() {
    // 控制条隐藏时把透镜一起收掉——否则画布留着最后一帧，按钮没了框还在
    place(EL.bar, visible() ? rectOf(document.getElementById("barCard"), 1) : null);
  }

  function markAll() {
    if (window.__lg && window.__lg.markChanged) window.__lg.markChanged();
  }

  // ── 播放期间持续刷新 ────────────────────────────────────────────────────────
  let raf = 0, last = 0, wasOn = false;
  const FPS = 24;
  function tick(ts) {
    raf = requestAnimationFrame(tick);
    const on = visible();
    if (on !== wasOn) { wasOn = on; sync(); markAll(); if (!on) { last = 0; return; } }
    if (!on) return;
    if (ts - last < 1000 / FPS) return;
    last = ts;
    sync();
    markAll();
  }

  async function init() {
    const LG = LiquidGlass;
    if (!LG) return;
    sync(); // 必须在 init 之前定位，否则库按默认尺寸建画布，左上角留小玻璃块
    window.__lg = new LG({ root, glassElements: layers });
    await window.__lg._start();
    sync();
    markAll();
    requestAnimationFrame(() => { sync(); markAll(); });
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(tick);
    window.__ltReady = true;
  }

  window.addEventListener("resize", () => { sync(); markAll(); });
  window.addEventListener("orientationchange", () => setTimeout(() => { sync(); markAll(); }, 150));
  document.addEventListener("transitionend", () => { sync(); markAll(); }, true);

  if (document.readyState === "complete") init();
  else window.addEventListener("load", init);
})();
