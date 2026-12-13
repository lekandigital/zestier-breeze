import "./styles/main.css";
import { BackgroundManager } from "./gl/BackgroundManager.js";
import { GlassEngine } from "./gl/GlassEngine.js";
import { renderStageDOM } from "./ui/StageLayout.js";
import { AeroInteractions } from "./ui/Interactions.js";

const STAGE_W = 1535;
const STAGE_H = 1024;

async function bootstrap() {
  const canvas = document.getElementById("aero-canvas");
  const stageEl = document.getElementById("aero-stage");
  renderStageDOM(stageEl);

  let currentScale = 1;
  let stageRect = { left: 0, top: 0, width: STAGE_W, height: STAGE_H };

  function updateStageLayout() {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    currentScale = Math.min(vw / STAGE_W, vh / STAGE_H);
    stageEl.style.transform = `scale(${currentScale})`;
    const w = STAGE_W * currentScale;
    const h = STAGE_H * currentScale;
    stageRect = {
      left: (vw - w) * 0.5,
      top: (vh - h) * 0.5,
      width: w,
      height: h
    };
  }

  updateStageLayout();

  let engine = null;
  let ui = null;

  const bgManager = new BackgroundManager(() => {
    if (engine) engine.needsBlurUpdate = true;
    if (ui) ui.syncAdaptiveContrast();
  });

  engine = new GlassEngine(canvas, bgManager, () => ({
    scale: currentScale,
    stageRect
  }));

  await Promise.all([bgManager.init(), engine.init()]);
  ui = new AeroInteractions(stageEl, engine, bgManager);

  window.setAeroBackground = async (source) => {
    await bgManager.setSource(source);
    engine.needsBlurUpdate = true;
    ui.syncAdaptiveContrast();
    engine.render(0.016);
    return true;
  };

  window.__AERO_ENGINE__ = engine;
  window.__AERO_BG__ = bgManager;

  const handleResize = () => {
    updateStageLayout();
    engine.resize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", handleResize);
  if (window.matchMedia) {
    window.matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`).addEventListener("change", handleResize);
  }

  let lastTime = performance.now();
  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;
    engine.render(dt);
    requestAnimationFrame(frame);
  }
  engine.render(0.016);
  requestAnimationFrame(frame);
}

bootstrap().catch((err) => {
  console.error("Aero bootstrap error:", err);
});
