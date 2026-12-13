import * as THREE from "three";
import defaultBgUrl from "../assets/aero-bg.png";
import liveVideoUrl from "../assets/live-bg.webm";

function makeSolidCanvas(color) {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 16;
  const ctx = c.getContext("2d");
  ctx.fillStyle = color;
  ctx.fillRect(0, 0, 16, 16);
  return c;
}

function makeColorfulCanvas() {
  const c = document.createElement("canvas");
  c.width = 1024;
  c.height = 684;
  const ctx = c.getContext("2d");

  const grad = ctx.createLinearGradient(0, 0, c.width, c.height);
  grad.addColorStop(0.0, "#ff2a85");
  grad.addColorStop(0.25, "#ff8a00");
  grad.addColorStop(0.50, "#ffe600");
  grad.addColorStop(0.72, "#00e676");
  grad.addColorStop(0.88, "#00b0ff");
  grad.addColorStop(1.0, "#7c4dff");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, c.width, c.height);

  // Crisp colorful shapes so refraction & blur gradients read unmistakably
  const orbs = [
    [220, 180, 170, "rgba(0, 229, 255, 0.72)"],
    [760, 190, 190, "rgba(255, 64, 129, 0.72)"],
    [520, 480, 220, "rgba(118, 255, 3, 0.65)"],
    [160, 560, 150, "rgba(255, 234, 0, 0.75)"],
    [890, 560, 160, "rgba(101, 31, 255, 0.72)"]
  ];
  for (const [x, y, r, col] of orbs) {
    const rg = ctx.createRadialGradient(x, y, r * 0.1, x, y, r);
    rg.addColorStop(0, col);
    rg.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = rg;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.strokeStyle = "rgba(255,255,255,0.45)";
  ctx.lineWidth = 10;
  for (let i = 0; i < 6; i++) {
    ctx.beginPath();
    ctx.moveTo(0, 90 + i * 110);
    ctx.bezierCurveTo(320, 20 + i * 95, 700, 180 + i * 95, c.width, 60 + i * 105);
    ctx.stroke();
  }
  return c;
}

export class BackgroundManager {
  constructor(onUpdate) {
    this.onUpdate = onUpdate;
    this.source = null;
    this.texture = null;
    this.isLive = false;
    this.sourceWidth = 1535;
    this.sourceHeight = 1024;
    this.activeObjectUrl = null;
    this.internalVideo = null;
    this.presetMode = "meadow";
    this.sampleCanvas = document.createElement("canvas");
    this.sampleCanvas.width = 16;
    this.sampleCanvas.height = 16;
    this.sampleCtx = this.sampleCanvas.getContext("2d", { willReadFrequently: true });
    this.meanLuma = 0.45;
    this.topRightLuma = 0.35;
  }

  async init() {
    await this.setPreset("meadow");
  }

  cleanupPrevious() {
    if (this.internalVideo) {
      this.internalVideo.pause();
      this.internalVideo.removeAttribute("src");
      this.internalVideo.load();
      this.internalVideo = null;
    }
    if (this.activeObjectUrl) {
      URL.revokeObjectURL(this.activeObjectUrl);
      this.activeObjectUrl = null;
    }
  }

  async setPreset(name) {
    this.presetMode = name;
    if (name === "meadow") {
      return this.setSource(defaultBgUrl, "meadow");
    }
    if (name === "white") {
      return this.setSource(makeSolidCanvas("#ffffff"), "white");
    }
    if (name === "black") {
      return this.setSource(makeSolidCanvas("#000000"), "black");
    }
    if (name === "colorful") {
      return this.setSource(makeColorfulCanvas(), "colorful");
    }
    if (name === "video") {
      const vid = document.createElement("video");
      vid.src = liveVideoUrl;
      vid.loop = true;
      vid.muted = true;
      vid.playsInline = true;
      vid.autoplay = true;
      this.internalVideo = vid;
      await vid.play().catch(() => {});
      return this.setSource(vid, "video", true);
    }
    return this.setSource(defaultBgUrl, "meadow");
  }

  async setSource(source, presetLabel = "custom", keepInternalVideo = false) {
    if (!keepInternalVideo) {
      this.cleanupPrevious();
      this.presetMode = presetLabel;
    }

    if (source instanceof Blob || source instanceof File) {
      const url = URL.createObjectURL(source);
      this.activeObjectUrl = url;
      const isVid = source.type && source.type.startsWith("video/");
      if (isVid) {
        const vid = document.createElement("video");
        vid.src = url;
        vid.loop = true;
        vid.muted = true;
        vid.playsInline = true;
        vid.autoplay = true;
        this.internalVideo = vid;
        await this.waitVideoReady(vid);
        await vid.play().catch(() => {});
        return this.bindVideo(vid);
      }
      const img = await this.loadImage(url);
      return this.bindStatic(img, img.naturalWidth || 1535, img.naturalHeight || 1024, false);
    }

    if (typeof source === "string") {
      const isVid = /\.(mp4|webm|ogg)(\?|$)/i.test(source) || source.startsWith("data:video/");
      if (isVid) {
        const vid = document.createElement("video");
        vid.crossOrigin = "anonymous";
        vid.src = source;
        vid.loop = true;
        vid.muted = true;
        vid.playsInline = true;
        vid.autoplay = true;
        this.internalVideo = vid;
        await this.waitVideoReady(vid);
        await vid.play().catch(() => {});
        return this.bindVideo(vid);
      }
      const img = await this.loadImage(source);
      return this.bindStatic(img, img.naturalWidth || 1535, img.naturalHeight || 1024, false);
    }

    if (source instanceof HTMLVideoElement) {
      await this.waitVideoReady(source);
      if (source.paused) {
        await source.play().catch(() => {});
      }
      return this.bindVideo(source);
    }

    if (source instanceof HTMLCanvasElement) {
      return this.bindStatic(source, source.width || 1024, source.height || 768, true);
    }

    if (source instanceof HTMLImageElement) {
      if (!source.complete || source.naturalWidth === 0) {
        await new Promise((resolve, reject) => {
          source.addEventListener("load", resolve, { once: true });
          source.addEventListener("error", reject, { once: true });
        });
      }
      return this.bindStatic(source, source.naturalWidth || 1535, source.naturalHeight || 1024, false);
    }

    throw new Error("Unsupported Aero background source");
  }

  loadImage(url) {
    return new Promise((resolve, reject) => {
      const img = new Image();
      if (!url.startsWith("data:") && !url.startsWith("blob:")) {
        img.crossOrigin = "anonymous";
      }
      img.onload = () => resolve(img);
      img.onerror = (e) => reject(e);
      img.src = url;
    });
  }

  waitVideoReady(vid) {
    if (vid.readyState >= 2 && vid.videoWidth > 0) return Promise.resolve();
    return new Promise((resolve) => {
      const done = () => {
        if (vid.videoWidth > 0) {
          vid.removeEventListener("loadeddata", done);
          vid.removeEventListener("canplay", done);
          resolve();
        }
      };
      vid.addEventListener("loadeddata", done);
      vid.addEventListener("canplay", done);
      setTimeout(resolve, 1500);
    });
  }

  bindStatic(element, w, h, liveCanvas) {
    if (this.texture) this.texture.dispose();
    const tex = new THREE.Texture(element);
    tex.colorSpace = THREE.NoColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.generateMipmaps = false;
    tex.needsUpdate = true;

    this.source = element;
    this.texture = tex;
    this.sourceWidth = Math.max(1, w);
    this.sourceHeight = Math.max(1, h);
    this.isLive = liveCanvas;
    this.sampleLuminance(element);
    if (this.onUpdate) this.onUpdate(true);
    return this;
  }

  bindVideo(video) {
    if (this.texture) this.texture.dispose();
    const tex = new THREE.VideoTexture(video);
    tex.colorSpace = THREE.NoColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.wrapS = THREE.ClampToEdgeWrapping;
    tex.wrapT = THREE.ClampToEdgeWrapping;
    tex.generateMipmaps = false;

    this.source = video;
    this.texture = tex;
    this.sourceWidth = Math.max(1, video.videoWidth || 640);
    this.sourceHeight = Math.max(1, video.videoHeight || 360);
    this.isLive = true;
    this.sampleLuminance(video);
    if (this.onUpdate) this.onUpdate(true);
    return this;
  }

  sampleLuminance(el) {
    try {
      this.sampleCtx.clearRect(0, 0, 16, 16);
      this.sampleCtx.drawImage(el, 0, 0, 16, 16);
      const data = this.sampleCtx.getImageData(0, 0, 16, 16).data;
      let total = 0;
      let trTotal = 0;
      let trCount = 0;
      for (let y = 0; y < 16; y++) {
        for (let x = 0; x < 16; x++) {
          const i = (y * 16 + x) * 4;
          const lum = (0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]) / 255;
          total += lum;
          if (x >= 10 && y <= 3) {
            trTotal += lum;
            trCount++;
          }
        }
      }
      this.meanLuma = total / 256;
      this.topRightLuma = trCount > 0 ? trTotal / trCount : this.meanLuma;
    } catch {
      this.meanLuma = 0.45;
      this.topRightLuma = 0.35;
    }
  }

  tick() {
    if (!this.texture || !this.isLive) return false;
    if (this.source instanceof HTMLVideoElement) {
      if (this.source.videoWidth > 0) {
        this.sourceWidth = this.source.videoWidth;
        this.sourceHeight = this.source.videoHeight;
      }
      if (this.source.readyState >= 2) {
        this.texture.needsUpdate = true;
        return true;
      }
      return false;
    }
    if (this.source instanceof HTMLCanvasElement) {
      this.sourceWidth = Math.max(1, this.source.width);
      this.sourceHeight = Math.max(1, this.source.height);
      this.texture.needsUpdate = true;
      return true;
    }
    return false;
  }
}
