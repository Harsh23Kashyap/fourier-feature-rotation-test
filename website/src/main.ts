import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface ImageCase {
  image: number;
  test_psnr: { posenc_0: number; posenc_45: number; gaussian_0: number; gaussian_45: number };
  D_p: number;
  D_g: number;
  axis_ratio: number;
}

const PREFS_KEY = "fourfeat-rotation-prefs";
const SVG = "http://www.w3.org/2000/svg";
const EXPORT_CLAIMS = ["C1", "C3", "C6", "C11", "C13"];

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const signed = (v: number) => (v > 0 ? "+" : "") + v.toFixed(2);

function svgEl(tag: string, attrs: Record<string, string | number>, parent?: Element): SVGElement {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  parent?.appendChild(el);
  return el;
}

// The method's own frequency rule: 2^linspace(0, 4, 128) - 1 cycles per crop along each axis.
const FREQS = Array.from({ length: 128 }, (_, k) => 2 ** ((4 * k) / 127) - 1);

function plateSvg(angleDeg: number, axisShare: number, label: string): SVGElement {
  const size = 200, c = size / 2, r = 88, top = FREQS[FREQS.length - 1];
  const svg = svgEl("svg", { viewBox: `0 0 ${size} ${size}`, role: "img", "aria-label": label });
  const half = 30 * axisShare;
  for (const base of [0, 90, 180, 270]) {
    const a0 = ((base + angleDeg - half) * Math.PI) / 180, a1 = ((base + angleDeg + half) * Math.PI) / 180;
    svgEl("path", { d: `M${c},${c} L${c + r * Math.cos(a0)},${c - r * Math.sin(a0)} A${r},${r} 0 0 0 ${c + r * Math.cos(a1)},${c - r * Math.sin(a1)} Z`, fill: "var(--sector)" }, svg);
  }
  svgEl("circle", { cx: c, cy: c, r, fill: "none", stroke: "var(--rule)" }, svg);
  for (const base of [0, 90, 180, 270]) {
    const a = ((base + angleDeg) * Math.PI) / 180;
    for (const f of FREQS.filter((_, k) => k % 4 === 0)) {
      const d = (Math.sqrt(f / top) * r * 0.96);
      svgEl("circle", { cx: c + d * Math.cos(a), cy: c - d * Math.sin(a), r: 2.2, fill: "var(--accent)" }, svg);
    }
  }
  return svg;
}

function renderPlate(img: ImageCase): void {
  const share = img.axis_ratio / (1 + img.axis_ratio);
  const host = $("#plate");
  host.replaceChildren();
  for (const [angle, name] of [[0, "0 degrees: frequencies on the image axes"], [45, "45 degrees: the same set rotated"]] as const) {
    const fig = document.createElement("figure");
    fig.appendChild(plateSvg(angle, share, `Positional encoding frequency set at ${name}`));
    const cap = document.createElement("figcaption");
    cap.textContent = name;
    fig.appendChild(cap);
    host.appendChild(fig);
  }
  $("#plate-cap").textContent =
    `Test image ${img.image}, our extension run: its photo carries ${img.axis_ratio.toFixed(2)} times as much spectral energy near the axes as near the diagonals (shaded sectors). ` +
    `Axis-aligned minus rotated test PSNR: ${signed(img.D_p)} dB. Gaussian control: ${signed(img.D_g)} dB.`;
}

function renderChart(images: ImageCase[], selected: number): void {
  const w = 640, rowH = 26, top = 28, left = 72, right = 24, h = top + rowH * images.length + 12;
  const lo = -2.3, hi = 0.9, x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const svg = svgEl("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": "Per-image differences in test PSNR for positional encoding and the Gaussian control" });
  svgEl("rect", { x: x(-0.3), y: top - 8, width: x(0.3) - x(-0.3), height: rowH * images.length + 8, fill: "var(--band)" }, svg);
  svgEl("line", { x1: x(0), x2: x(0), y1: top - 8, y2: h - 12, stroke: "var(--muted)" }, svg);
  for (const [v, t] of [[-0.3, "-0.3"], [0, "0"], [0.3, "+0.3"]] as const) {
    const tx = svgEl("text", { x: x(v), y: 14, "text-anchor": "middle" }, svg);
    tx.textContent = t;
  }
  images.forEach((img, i) => {
    const y = top + i * rowH + rowH / 2;
    if (img.image === selected) svgEl("rect", { x: 4, y: y - rowH / 2 + 2, width: w - 8, height: rowH - 4, fill: "none", stroke: "var(--accent)", rx: 3 }, svg);
    svgEl("line", { x1: left, x2: w - right, y1: y, y2: y, stroke: "var(--rule)" }, svg);
    const lab = svgEl("text", { x: 12, y: y + 4 }, svg);
    lab.textContent = `Test ${img.image}`;
    svgEl("line", { x1: x(img.D_g), x2: x(img.D_p), y1: y, y2: y, stroke: "var(--rule)", "stroke-width": 3 }, svg);
    svgEl("circle", { cx: x(img.D_g), cy: y, r: 5, fill: "var(--card)", stroke: "var(--control)", "stroke-width": 2 }, svg);
    svgEl("circle", { cx: x(img.D_p), cy: y, r: 5, fill: "var(--accent)" }, svg);
  });
  $("#chart").replaceChildren(svg);
}

function sheetTable(img: ImageCase): HTMLElement {
  const wrap = document.createElement("div");
  const table = document.createElement("table");
  table.className = "sheet-table";
  table.innerHTML = "<caption class='note' style='text-align:left'>Test PSNR in dB on the held-out pixels</caption><thead><tr><th scope='col'>Mapping</th><th scope='col'>0 degrees</th><th scope='col'>45 degrees</th><th scope='col'>Difference</th></tr></thead>";
  const body = document.createElement("tbody");
  const rows: [string, number, number, number][] = [
    ["Positional encoding", img.test_psnr.posenc_0, img.test_psnr.posenc_45, img.D_p],
    ["Gaussian (control)", img.test_psnr.gaussian_0, img.test_psnr.gaussian_45, img.D_g],
  ];
  for (const [name, a, b, d] of rows) {
    const tr = document.createElement("tr");
    for (const [i, v] of [name, a.toFixed(2), b.toFixed(2), signed(d)].entries()) {
      const cell = document.createElement(i === 0 ? "th" : "td");
      if (i === 0) cell.setAttribute("scope", "row");
      cell.textContent = v;
      tr.appendChild(cell);
    }
    body.appendChild(tr);
  }
  table.appendChild(body);
  const scroll = document.createElement("div");
  scroll.className = "scroll-region";
  scroll.setAttribute("role", "region");
  scroll.setAttribute("aria-label", `Fits for test image ${img.image}`);
  scroll.tabIndex = 0;
  scroll.appendChild(table);
  wrap.appendChild(scroll);
  const read = document.createElement("p");
  read.className = "sheet-read";
  const lead = img.D_p > 0 ? "The axis-aligned version scored higher" : "The rotated version scored higher";
  const inBand = Math.abs(img.D_g) <= 0.3 ? "inside" : "outside";
  read.textContent = `${lead} on this image. The control moved ${signed(img.D_g)} dB, ${inBand} the plus or minus 0.3 dB margin. Axis to diagonal energy ratio ${img.axis_ratio.toFixed(2)}. Differences are taken before rounding.`;
  wrap.appendChild(read);
  return wrap;
}

function render(data: StudyData): void {
  const images = data.images as ImageCase[];
  const ids = images.map((i) => i.image);
  const prefs = readPrefs(PREFS_KEY, { image: 3, compare: 9 });
  let current = ids.includes(prefs.image) ? prefs.image : 3;
  let compare = ids.includes(prefs.compare) && prefs.compare !== current ? prefs.compare : ids.find((i) => i !== current)!;
  const byId = (id: number) => images.find((i) => i.image === id)!;

  const list = $("#image-list");
  list.replaceChildren();
  for (const img of images) {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.image = String(img.image);
    b.innerHTML = `<span>Test image ${img.image}</span><span class="mono">${signed(img.D_p)} dB</span>`;
    b.addEventListener("click", () => select(img.image));
    li.appendChild(b);
    list.appendChild(li);
  }
  const sel = $<HTMLSelectElement>("#compare");
  sel.addEventListener("change", () => { compare = Number(sel.value); draw(); });

  const claims = $("#claim-list");
  claims.replaceChildren(...data.claims.map((c) => { const li = document.createElement("li"); li.textContent = `${c.id}: ${c.text}`; return li; }));

  function select(id: number): void { current = id; if (compare === id) compare = ids.find((i) => i !== id)!; draw(); }
  function draw(): void {
    const img = byId(current);
    list.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.image === String(current))));
    $("#sheet-title").textContent = `Test image ${current}`;
    $("#sheet").replaceChildren(sheetTable(img));
    sel.replaceChildren(...ids.filter((i) => i !== current).map((i) => { const o = document.createElement("option"); o.value = String(i); o.textContent = `Test image ${i}`; o.selected = i === compare; return o; }));
    const other = byId(compare);
    const head = document.createElement("h4");
    head.textContent = `Test image ${compare}`;
    $("#compare-sheet").replaceChildren(head, sheetTable(other));
    renderPlate(img);
    renderChart(images, current);
    writePrefs(PREFS_KEY, { image: current, compare });
  }

  const playState = $("#playstate");
  const playback = new Playback(ids.length, 900, (i) => select(ids[i]), (s) => { playState.textContent = s; });
  $("#play").addEventListener("click", () => { if (playState.textContent === "done") playback.reset(); playback.play(); });
  $("#pause").addEventListener("click", () => playback.pause());
  if (reducedMotion.matches) playState.textContent = "Playback is off because reduced motion is on";

  $("#export").addEventListener("click", () => {
    const pick = (img: ImageCase) => ({ image: img.image, test_psnr: img.test_psnr, D_p: img.D_p, D_g: img.D_g, axis_ratio: img.axis_ratio });
    downloadJson(`fourfeat-rotation-test-images-${current}-vs-${compare}.json`,
      { setting: "128 pixel crops, 400 steps, one seed; positional encoding scale 4, Gaussian sigma 2.5", images: [pick(byId(current)), pick(byId(compare))] },
      data, EXPORT_CLAIMS);
  });
  draw();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.images) || data.images.length === 0) throw new Error("no images");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "The saved results could not be loaded";
    app.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
