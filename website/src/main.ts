import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  id: string;
  title: string;
  setting: string;
  claim_ids: string[];
  log_pct: string;
  pcen_pct: string;
  n?: string;
  diff_pts?: string;
  ci_pts?: [string, string];
}

const PREFS_KEY = "urbansound-salience-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function pairs(list: HTMLElement, rows: [string, string][]): void {
  list.replaceChildren();
  for (const [k, v] of rows) { list.append(el("dt", k), el("dd", v)); }
}

function caseRows(c: Case): [string, string][] {
  const rows: [string, string][] = [["Log-mel accuracy", `${c.log_pct}%`], ["PCEN accuracy", `${c.pcen_pct}%`]];
  if (c.n) rows.push(["Slices scored", c.n]);
  if (c.diff_pts && c.ci_pts) rows.push(["PCEN minus log", `${c.diff_pts} points, 95% interval ${c.ci_pts[0]} to ${c.ci_pts[1]}`]);
  else rows.push(["Interval", "none computed for this pair"]);
  return rows;
}

function meterSvg(c: Case): SVGSVGElement {
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", "0 0 200 20");
  svg.setAttribute("preserveAspectRatio", "none");
  svg.setAttribute("aria-hidden", "true");
  svg.classList.add("strip");
  const x = (p: string) => (parseFloat(p) / 100) * 192 + 4;
  const add = (tag: string, attrs: Record<string, string>) => {
    const n = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    svg.append(n);
  };
  add("line", { x1: "4", x2: "196", y1: "10", y2: "10", class: "track" });
  for (const t of [0, 25, 50, 75, 100]) add("line", { x1: String(4 + t * 1.92), x2: String(4 + t * 1.92), y1: "6", y2: "14", class: "tick" });
  add("line", { x1: String(x(c.pcen_pct)), x2: String(x(c.log_pct)), y1: "10", y2: "10", class: "gap" });
  return svg;
}

function marks(c: Case): HTMLElement {
  // Dots are HTML so they stay round when the strip stretches with the row.
  const wrap = el("span", undefined, "marks");
  const log = el("span", undefined, "mark mark-log");
  const pcen = el("span", undefined, "mark mark-pcen");
  log.style.left = `${(parseFloat(c.log_pct) / 100) * 96 + 2}%`;
  pcen.style.left = `${(parseFloat(c.pcen_pct) / 100) * 96 + 2}%`;
  wrap.append(meterSvg(c), pcen, log);
  return wrap;
}

function render(data: StudyData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c as { id: string; text: string; label?: string; display_values: string[] }]));
  const cases = data.cases as Case[];
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => {
    const c = claims.get(n.dataset.claim!);
    n.textContent = c ? c.text : "";
  });
  document.querySelectorAll<HTMLElement>("[data-case]").forEach((n) => {
    const c = (data.cases as Case[]).find((x) => x.id === n.dataset.case);
    n.textContent = c ? String(c[n.dataset.field as keyof Case] ?? "") : "";
  });
  document.querySelector("#verdict")!.textContent = String(data.verdict);
  const list = document.querySelector("#claim-list")!;
  list.replaceChildren(...data.claims.map((c) => el("li", `${c.id} (${(c as { label?: string }).label ?? ""}): ${c.text}`)));

  const prefs = readPrefs(PREFS_KEY, { selected: cases[0].id, compare: cases[1].id });
  const valid = (id: unknown, fb: string) => (typeof id === "string" && cases.some((c) => c.id === id) ? id : fb);
  let selected = valid(prefs.selected, cases[0].id);
  let compare = valid(prefs.compare, cases[1].id);

  const rows = document.querySelector<HTMLElement>("#rows")!;
  rows.replaceChildren();
  for (const c of cases) {
    const label = el("label", undefined, "row");
    label.dataset.case = c.id;
    const input = el("input");
    input.type = "radio";
    input.name = "case";
    input.value = c.id;
    input.checked = c.id === selected;
    input.addEventListener("change", () => { selected = c.id; update(); });
    const name = el("span", c.title, "row-name");
    const fig = el("span", `${c.log_pct} to ${c.pcen_pct}`, "row-fig");
    label.append(input, name, marks(c), fig);
    rows.append(label);
  }
  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  sel.replaceChildren(...cases.map((c) => { const o = el("option", c.title); o.value = c.id; return o; }));
  sel.value = compare;
  sel.addEventListener("change", () => { compare = sel.value; update(); });

  function update(): void {
    const a = cases.find((c) => c.id === selected)!;
    const b = cases.find((c) => c.id === compare)!;
    rows.querySelectorAll<HTMLElement>(".row").forEach((r) => {
      const on = r.dataset.case === selected;
      r.classList.toggle("on", on);
      r.querySelector("input")!.checked = on;
    });
    document.querySelector("#ev-title")!.textContent = a.title;
    document.querySelector("#ev-setting")!.textContent = a.setting;
    pairs(document.querySelector("#ev-list")!, caseRows(a));
    document.querySelector("#ev-claims")!.textContent = a.claim_ids.map((id) => `${id}: ${claims.get(id)?.text ?? ""}`).join(" ");
    pairs(document.querySelector("#cmp-list")!, [[b.title, `log-mel ${b.log_pct}%, PCEN ${b.pcen_pct}%${b.diff_pts ? `, change ${b.diff_pts} points` : ""}`]]);
    writePrefs(PREFS_KEY, { selected, compare });
  }
  update();

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const pb = new Playback(cases.length, 1200, (i) => { selected = cases[i].id; update(); }, (s) => {
    playstate.textContent = s;
    pause.hidden = s !== "playing";
    play.hidden = s === "playing" || reducedMotion.matches;
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; if (reducedMotion.matches) { pb.pause(); playstate.textContent = "reduced motion: all rows shown at once"; } };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.onclick = () => { pb.reset(); pb.play(); };
  pause.onclick = () => pb.pause();

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const a = cases.find((c) => c.id === selected)!;
    const b = cases.find((c) => c.id === compare)!;
    const ids = [...new Set([...a.claim_ids, ...b.claim_ids])];
    downloadJson(`urbansound-pcen-comparison-${a.id}-vs-${b.id}.json`, { kind: "condition comparison", selected: a, compared_with: b }, data, ids);
  };
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || (data.cases as unknown[]).length < 2) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
  document.querySelector<HTMLElement>("#foot")!.hidden = false;
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
