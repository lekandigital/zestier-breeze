import { icon } from "./icons.js";
import { installAtmosphere } from "./atmosphere.js";

const stage = document.querySelector("#desktop");
const canvas = document.querySelector("#optics");
const status = document.querySelector("#status");
const query = new URLSearchParams(location.search);
const checker = query.get("bg") === "checker";
const forceCSS = query.get("glass") === "css";
const background = checker ? "./assets/checkerboard.png" : "./assets/wallpaper.png";
const iconButton = (name, size, label, className = "", attributes = "") =>
  `<button class="control ${className}" type="button" aria-label="${label}" ${attributes}>${icon(name, size)}</button>`;

stage.dataset.background = checker ? "checker" : "wallpaper";
installAtmosphere(stage);

const navigation = [
  ["home", 29, "Home"],
  ["search", 26, "Search"],
  ["bell", 27, "Notifications"],
  ["mail", 26, "Messages"],
  ["compass", 26, "Explore"],
  ["bookmark", 26, "Bookmarks"],
  ["list", 26, "Lists"],
  ["people", 27, "Communities"],
  ["x", 25, "X"],
  ["user", 26, "Profile"],
  ["circle-dots", 26, "More"]
];
const navItems = document.querySelector("#nav-items");
navItems.innerHTML = navigation.map(([name, size, label], i) => `
  <button class="control nav-item" type="button" aria-label="${label}" ${i === 0 ? 'aria-current="page"' : ""}>
    <span class="selection glass" data-surface="selection" aria-hidden="true"></span>
    ${icon(name, size)}
    ${i === 2 ? '<span class="nav-badge glass" data-surface="navBadge" aria-hidden="true"></span>' : ""}
  </button>
`).join("");

const composeTools = [
  ["media", "Media"], ["gif", "GIF"], ["poll", "Poll"], ["smile", "Emoji"],
  ["schedule", "Schedule"], ["location", "Location"]
];
document.querySelector("#compose-tools").innerHTML = composeTools
  .map(([name, label]) => iconButton(name, 23, label)).join("");

const postActions = [
  ["reply", "Reply"], ["repost", "Repost"], ["heart", "Like"], ["chart", "Views"], ["share", "Share"]
];
const posts = document.querySelector("#feed");
posts.innerHTML = Array.from({ length: 4 }, (_, index) => `
  <article class="post" aria-label="Post ${index + 1}">
    ${index < 3 ? '<div class="post-avatar glass" data-surface="postAvatar" aria-hidden="true"></div>' : ""}
    ${iconButton("more", 22, "Post options", "post-more", 'aria-pressed="false"')}
    ${index < 3 ? `<div class="post-actions">${postActions
      .map(([name, label]) => iconButton(name, 20, label, "", 'aria-pressed="false"')).join("")}</div>` : ""}
  </article>
`).join("");

document.querySelector("#right-rows").innerHTML = Array.from({ length: 4 }, () =>
  `<div class="right-row">${iconButton("more", 22, "Item options", "", 'aria-pressed="false"')}</div>`
).join("");

for (const element of stage.querySelectorAll("[data-icon]")) {
  element.innerHTML = icon(element.dataset.icon, Number(element.dataset.size));
}

const settings = document.querySelector(".settings");
const appearance = document.querySelector("#appearance");
const checkerSwitch = document.querySelector("#checker");
const cssSwitch = document.querySelector("#css-glass");
checkerSwitch.checked = checker;
cssSwitch.checked = forceCSS;

function toggleAppearance(open) {
  appearance.hidden = !open;
  settings.setAttribute("aria-expanded", String(open));
}

function setOption(key, value, enabled) {
  const url = new URL(location.href);
  if (enabled) url.searchParams.set(key, value);
  else url.searchParams.delete(key);
  location.assign(url);
}

settings.addEventListener("click", () => toggleAppearance(appearance.hidden));
checkerSwitch.addEventListener("change", () => setOption("bg", "checker", checkerSwitch.checked));
cssSwitch.addEventListener("change", () => setOption("glass", "css", cssSwitch.checked));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !appearance.hidden) {
    toggleAppearance(false);
    settings.focus();
  }
});
document.addEventListener("click", (event) => {
  if (!appearance.hidden && !appearance.contains(event.target) && !settings.contains(event.target)) {
    toggleAppearance(false);
  }
});

let optics;
function fit() {
  const scale = Math.min(innerWidth / 1535, innerHeight / 1024);
  stage.style.setProperty("--desktop-scale", String(scale));
  optics?.draw();
}
fit();
window.addEventListener("resize", fit);

const search = document.querySelector(".search");
const searchField = search.querySelector("input");
search.addEventListener("submit", (event) => {
  event.preventDefault();
  status.textContent = searchField.value.trim() ? `Search for ${searchField.value.trim()}` : "";
});

navItems.addEventListener("click", (event) => {
  const item = event.target.closest(".nav-item");
  if (!item) return;
  navItems.querySelector("[aria-current]")?.removeAttribute("aria-current");
  item.setAttribute("aria-current", "page");
  if (item.getAttribute("aria-label") === "Search") searchField.focus();
  optics?.draw();
});

const draft = document.querySelector("#draft");
document.querySelector(".compose-button").addEventListener("click", () => draft.focus());
document.querySelector(".composer").addEventListener("submit", (event) => {
  event.preventDefault();
  const copy = draft.value.trim();
  if (!copy) {
    draft.focus();
    return;
  }
  const post = posts.firstElementChild;
  const paragraph = post.querySelector(".post-copy") ?? document.createElement("p");
  paragraph.className = "post-copy";
  paragraph.textContent = copy;
  post.append(paragraph);
  draft.value = "";
  status.textContent = "Post published in the demo timeline.";
});

stage.addEventListener("click", (event) => {
  const toggle = event.target.closest("button[aria-pressed]");
  if (toggle) toggle.setAttribute("aria-pressed", String(toggle.getAttribute("aria-pressed") !== "true"));
});

function useCSS() {
  optics = undefined;
  canvas.hidden = true;
  stage.dataset.renderer = "css";
}

canvas.addEventListener("webglcontextlost", useCSS);
async function start() {
  try {
    const image = new Image();
    image.src = background;
    await image.decode();
    if (forceCSS) return;

    const { mountGlass } = await import("./glass.js");
    optics = mountGlass(stage, canvas, image, checker);
    if (!optics) return;

    stage.dataset.renderer = "webgl";
    canvas.hidden = false;
    optics.draw();
  } catch {
    useCSS();
  } finally {
    window.benchReady = true;
  }
}

useCSS();
start();
