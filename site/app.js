{
const $ = (s, r = document) => r.querySelector(s), main = $("#main");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const link = u => /^https?:\/\//.test(u) ? esc(u) : "#home";
const KINDS = {"notification":"Notification","exam-date":"Exam date","admit-card":"Admit card","answer-key":"Answer key","result":"Result","score-card":"Score card","cut-off":"Cut-off","syllabus":"Syllabus"};
const DAY = 864e5;
const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
const ICONS = {"Civil services": "M4 20h16M6 20v-9M10 20v-9M14 20v-9M18 20v-9M3 11l9-7 9 7z", "Defence": "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z", "Police": "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM9 12l2 2 4-4",
  "Engineering": "M14 6a4 4 0 0 0 5 5l-9 9-4-4 9-9zM14 6l3-3 4 4-3 3", "SSC": "M7 3h8l4 4v14H7zM11 11h5M11 15h5", "Railways": "M6 4h12v12H6zM6 11h12M9 20l2-4M15 20l-2-4M9 14h.01M15 14h.01", "Banking": "M3 7h18v11H3zM12 15a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5",
  "Medical": "M9 4h6v5h5v6h-5v5H9v-5H4V9h5z", "University": "M2 9l10-5 10 5-10 5zM6 11v5c3 3 9 3 12 0v-5", "Teaching": "M4 5h16v11H4zM8 20l4-4 4 4M8 9h8", "Management": "M4 8h16v12H4zM9 8V5h6v3M4 13h16", "Law": "M12 4v16M8 20h8M5 7h14M5 7l-3 7h6zM19 7l-3 7h6z"};
const icon = c => `<div class="ic">${svg(ICONS[c] || ICONS.SSC)}</div>`;
const STAR = svg("M12 3l2.7 5.8 6.3.8-4.6 4.4 1.2 6.3L12 17.2 6.4 20.3 7.6 14 3 9.6l6.3-.8z"), FIND = svg("M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14M20 20l-4-4");
let cat, feed = {items: [], sources: []}, byId = {}, follow = [], limit = 30;
let homeKind = "";
const f = {q: "", eq: "", kind: "", exam: "", scope: ""};
try { follow = JSON.parse(localStorage.getItem("follow")) || []; } catch {}

// Dates in the catalogue are calendar days in India.
const today = () => new Date(new Date().toLocaleDateString("en-CA", {timeZone: "Asia/Kolkata"}) + "T00:00Z");
const day = s => new Date(s + "T00:00Z");
const fmt = (s, o) => day(s).toLocaleDateString("en-IN", {day: "numeric", month: "short", timeZone: "UTC", ...o});
function ago(iso) {
  const m = Math.max(0, Math.round((Date.now() - new Date(iso)) / 6e4));
  return m < 1 ? "just now" : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} d ago`;
}
const upcoming = () => cat.dates.filter(d => day(d.end || d.start) >= today()).sort((a, b) => a.start < b.start ? -1 : 1);
const left = d => { const n = Math.round((day(d.start) - today()) / DAY); return n < 0 ? "under way" : n === 0 ? "today" : n === 1 ? "tomorrow" : `in ${n} days`; };

// Many outlets report the same event: show the newest and fold the rest under it.
function fold(items) {
  const g = new Map();
  for (const i of items) { const k = i.official ? i.id : [i.exam, i.kind, i.unconfirmed, (i.date || "").slice(0, 10)].join(); g.has(k) ? g.get(k).push(i) : g.set(k, [i]); }
  return [...g.values()];
}
const itemHtml = ([i, ...more]) => `<li><div class="head"><span class="kind ${esc(i.kind)}">${KINDS[i.kind] || "Update"}</span>${i.unconfirmed ? '<span class="warn">Not confirmed</span>' : i.official ? '<span class="ok">Official</span>' : ""}<time>${i.date ? ago(i.date) : "On site now"}</time></div>
<a class="t" href="${link(i.url)}" target="_blank" rel="noopener noreferrer">${esc(i.title)}</a>
<div class="meta"><a href="#exam-${esc(i.exam)}">${esc(byId[i.exam]?.name)}</a>, from ${esc(i.source)}${i.official ? " website" : ""}</div>${more.length ? `<details><summary>${more.length} more report${more.length > 1 ? "s" : ""} that day</summary>${more.map(m => `<p><a href="${link(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.title)}</a> <span class="meta">${esc(m.source)}</span></p>`).join("")}</details>` : ""}</li>`;
const list = (items, none, n = 40) => items.length ? `<ul class="feed">${fold(items).slice(0, n).map(itemHtml).join("")}</ul>` : `<p class="empty">${none}</p>`;
const star = e => `<button class="star" data-follow="${e.id}" aria-pressed="${follow.includes(e.id)}" aria-label="Follow ${esc(e.name)}" title="Follow">${STAR}</button>`;
const opts = (rows, v) => rows.map(([a, b]) => `<option value="${esc(a)}"${a === v ? " selected" : ""}>${esc(b)}</option>`).join("");

function countdown(d) {
  const n = Math.round((day(d.start) - today()) / DAY), now = n < 2;
  return `<a class="up${now ? " now" : ""}" href="#exam-${d.exam}"><b>${now ? (n < 0 ? "Under way" : n ? "Tomorrow" : "Today") : `${n} <small>days</small>`}</b><strong>${esc(byId[d.exam].name)}</strong><span>${esc(d.what)}</span><span>${fmt(d.start)}${d.end ? " to " + fmt(d.end) : ""}${d.certainty === "tentative" ? ", tentative" : ""}</span></a>`;
}
const dateRows = (ds, plain) => ds.map(d => `<div class="when"><time datetime="${d.start}"><b>${day(d.start).getUTCDate()}</b>${fmt(d.start, {day: undefined, year: "2-digit"})}</time><div>${plain ? `<strong>${esc(d.what)}</strong>` : `<a href="#exam-${d.exam}">${esc(byId[d.exam].name)}</a><div>${esc(d.what)}</div>`}
<div class="meta">${d.end ? `Until ${fmt(d.end)}. ` : ""}${d.certainty === "tentative" ? '<span class="warn">Tentative.</span> ' : ""}<a href="${link(d.source)}" target="_blank" rel="noopener noreferrer">Source</a></div></div><span class="left">${left(d)}</span></div>`).join("");
const num = v => v == null ? "–" : esc(+(+v).toFixed(2));   // percentiles run to 7 decimals; the source has them in full
const CATS = [["UR", "General"], ["EWS", "EWS"], ["OBC", "OBC"], ["SC", "SC"], ["ST", "ST"]];
const cutTable = (rows, named) => `<div class="scroll card"><table class="stack"><thead><tr><th>${named ? "Exam and stage" : "Stage"}</th>${CATS.map(c => `<th>${c[1]}</th>`).join("")}<th>Source</th></tr></thead><tbody>${rows.map(r =>
  `<tr><td data-l="Stage"><span>${named ? `<a href="#exam-${r.exam}">${esc(byId[r.exam].name)}</a> ` : ""}${esc(r.year)} ${esc(r.stage)}</span><small>${esc(r.unit)}${r.note ? ". " + esc(r.note) : ""}</small></td>${CATS.map(c => `<td class="n" data-l="${c[1]}">${num(r[c[0]])}</td>`).join("")}<td data-l="Source"><a href="${link(r.source)}" target="_blank" rel="noopener noreferrer">View</a></td></tr>`).join("")}</tbody></table></div>`;

const views = {
  home() {
    const near = upcoming().slice(0, 10), mine = feed.items.filter(i => follow.includes(i.exam));
    return `<section class="hero"><h1>Find your exam. Never miss a date.</h1>
<p>Notifications, admit cards, results, cut-offs and syllabus for ${cat.exams.length} central and state exams.</p>
<form id="find">${FIND}<input id="home-q" type="search" placeholder="Exam, state or topic" aria-label="Search exams, states or updates"><button class="main">Search</button></form>
<div class="quick">${["upsc-cse", "ssc-cgl", "rrb-ntpc", "ibps-po", "jee-main", "neet-ug", "ctet"].map(x => `<a href="#exam-${x}">${esc(byId[x].name)}</a>`).join("")}</div></section>
<section class="next" aria-label="Coming up"><div class="rail" tabindex="0">${near.map(countdown).join("")}</div></section>
${follow.length ? `<section><div class="top"><h2>Exams you follow</h2><a href="#exams">Manage</a></div>${list(mine, "Nothing new for the exams you follow.", 6)}</section>` : ""}
<section><div class="top"><h2>Latest updates</h2><a href="#updates">See all</a></div>
<div class="chips">${[["", "All"], ...Object.entries(KINDS)].map(([k, v]) => `<button data-home="${k}" aria-pressed="${homeKind === k}">${v}</button>`).join("")}</div><div id="homefeed"></div></section>
<section><div class="top"><h2>Browse by field</h2><a href="#exams">All exams</a></div>${examGroups(cat.exams, 1)}</section>`;
  },
  updates() {
    return `<section><div class="top"><h1>Updates</h1></div><div class="tools">
<input id="q" type="search" value="${esc(f.q)}" placeholder="Search updates" aria-label="Search updates">
<select id="scope" aria-label="Central or state">${opts([["", "All India and states"], ["central", "Central exams"], ...[...new Set(cat.exams.map(e => e.state).filter(Boolean))].sort().map(s => [s, s])], f.scope)}</select>
<select id="exam" aria-label="Exam">${opts([["", "All exams"], ...cat.exams.map(e => [e.id, e.name])], f.exam)}</select></div>
<div class="chips" id="kinds">${[["", "All types"], ...Object.entries(KINDS)].map(([k, v]) => `<button data-set="${k}" aria-pressed="${f.kind === k}">${v}</button>`).join("")}</div><div id="results"></div></section>`;
  },
  exams() {
    return `<section><div class="top"><h1>Exams</h1><p>Tap the star to follow an exam on this device.</p></div>
<input id="eq" type="search" placeholder="Search exams, bodies or states" aria-label="Search exams" value="${esc(f.eq)}"><div id="egroups"></div></section>`;
  },
  dates() { return `<section><div class="top"><h1>Key dates</h1><p>Hand-checked list, last reviewed ${fmt(cat.reviewed, {year: "numeric"})}. Newer changes appear in <a href="#updates">updates</a>.</p></div><div class="card">${dateRows(upcoming()) || '<p class="empty">No upcoming dates listed.</p>'}</div></section>`; },
  cutoffs() {
    return `<section><div class="top"><h1>Previous cut-offs</h1></div><p>Published figures only, last reviewed ${fmt(cat.reviewed, {year: "numeric"})}. A dash means we have not found a published figure.</p><br>${cutTable(cat.cutoffs, true)}</section>
<section><div class="top"><h2>Cut-offs in the news</h2></div>${list(feed.items.filter(i => i.kind === "cut-off" && !i.unconfirmed), "No cut-off reports in the current feed.", 20)}</section>`;
  },
  states() {
    return `<section><div class="top"><h1>States and union territories</h1><p>Official recruitment portals, with the exams tracked here.</p></div><div class="cards">${cat.states.map(s => {
      const n = s.name.replace(" (UT)", ""), ex = cat.exams.filter(e => e.state === n);
      return `<div class="card"><h3>${esc(s.name)}</h3><div class="links">${s.bodies.map(b => `<a href="${link(b.url)}" target="_blank" rel="noopener noreferrer">${esc(b.name)}</a>`).join("")}</div>${ex.length ? `<p class="meta" style="margin-top:10px">Tracked here: ${ex.map(e => `<a href="#exam-${e.id}">${esc(e.name)}</a>`).join(", ")}</p>` : ""}</div>`; }).join("")}</div></section>`;
  },
  exam(id) {
    const e = byId[id]; if (!e) return `<section><h1>Exam not found</h1><p><a href="#exams">See all exams</a></p></section>`;
    const its = feed.items.filter(i => i.exam === id), ds = upcoming().filter(d => d.exam === id), cs = cat.cutoffs.filter(c => c.exam === id);
    return `<section class="exam"><h1>${esc(e.name)}</h1><p>${esc(e.full)}. Conducted by ${esc(e.by)}${e.state ? ", " + esc(e.state) : ""}.</p>
<div class="act"><a href="${link(e.site)}" target="_blank" rel="noopener noreferrer">Official site${svg("M8 16L17 7M9 7h8v8")}</a><button data-follow="${e.id}" aria-pressed="${follow.includes(e.id)}">${follow.includes(e.id) ? "Following" : "Follow"}</button></div></section>
<section class="split"><div><div class="top"><h2>Latest updates</h2></div>${list(its, `No updates for ${esc(e.name)} in the last few weeks. Check the official site.`, 10)}${fold(its).length > 10 ? `<button class="more" data-all="${e.id}">All ${esc(e.name)} updates</button>` : ""}</div>
<aside class="stack-cards"><div class="card"><h3>Key dates</h3>${dateRows(ds, 1) || '<p class="empty">No confirmed dates listed.</p>'}</div>
<div class="card"><h3>Selection stages</h3><ol class="steps">${e.stages.map(s => `<li>${esc(s)}</li>`).join("")}</ol></div>
<div class="card"><h3>Who can apply</h3><p class="meta" style="margin-top:6px">${esc(e.who)}. Relaxations are set in each notification.</p></div></aside></section>
<section><div class="top"><h2>Previous cut-offs</h2></div>${cs.length ? cutTable(cs) : `<div class="card"><p class="meta">No published figures added yet. Cut-off reports appear in the updates above; the official list is on the <a href="${link(e.site)}" target="_blank" rel="noopener noreferrer">${esc(e.by)} site</a>.</p></div>`}</section>
<section><div class="top"><h2>Syllabus outline</h2><p>The syllabus in the current notification is final.</p></div><div class="cards">${e.syllabus.map(s => `<div class="card"><h3>${esc(s.paper)}</h3><p class="meta" style="margin-top:6px">${esc(s.topics)}</p></div>`).join("")}</div></section>`;
  }
};
function examGroups(rows, brief) {
  const g = Object.groupBy ? Object.groupBy(rows, e => e.state ? "State exams" : e.cat) : rows.reduce((a, e) => ((a[e.state ? "State exams" : e.cat] ??= []).push(e), a), {});
  if (brief) return `<div class="cards">${Object.entries(g).map(([k, v]) => `<div class="card tile">${icon(k === "State exams" ? "Civil services" : k)}<div><a href="#${k === "State exams" ? "states" : "exams"}" data-field="${k}">${k}</a><span>${v.slice(0, 3).map(e => esc(e.name)).join(", ")}${v.length > 3 ? ` and ${v.length - 3} more` : ""}</span></div></div>`).join("")}</div>`;
  return Object.entries(g).map(([k, v]) => `<div class="group"><h2>${k}</h2><div class="cards">${v.map(e => `<div class="card tile">${icon(e.cat)}<div><a href="#exam-${e.id}">${esc(e.name)}</a><span>${esc(e.full)}</span></div>${star(e)}</div>`).join("")}</div></div>`).join("") || '<p class="empty">No exam matches. Try a shorter word, or look under <a href="#states">States</a>.</p>';
}
const has = (text, q) => q.toLowerCase().split(/\s+/).every(w => text.toLowerCase().includes(w));
function matches() {
  return feed.items.filter(i => { const e = byId[i.exam] || {};
    return (!f.kind || i.kind === f.kind) && (!f.exam || i.exam === f.exam) && (!f.scope || e.scope === f.scope || e.state === f.scope) && has(`${i.title} ${e.name} ${e.full} ${e.state || ""} ${e.by} ${KINDS[i.kind]}`, f.q); });
}
function fill() {
  if ($("#homefeed")) $("#homefeed").innerHTML = list(feed.items.filter(i => !i.unconfirmed && (!homeKind || i.kind === homeKind)), "Nothing of this type in the current feed.", 9);
  if ($("#results")) { const m = matches();
    $("#results").innerHTML = `<p class="meta">${m.length} update${m.length === 1 ? "" : "s"}</p>` + list(m, "Nothing matches. Clear a filter or try another word.", limit) + (fold(m).length > limit ? '<button class="more main" data-more>Show more</button>' : ""); }
  if ($("#egroups")) $("#egroups").innerHTML = examGroups(cat.exams.filter(e => has(`${e.name} ${e.full} ${e.by} ${e.state || ""} ${e.cat}`, $("#eq").value)));
}
function draw(move) {
  const h = location.hash.slice(1) || "home", v = h.startsWith("exam-") ? "exam" : h;
  if (h === "main") return;
  main.innerHTML = (views[v] || views.home)(h.slice(5)); fill();
  document.querySelectorAll("nav a").forEach(a => a.hash === "#" + (v === "exam" ? "exams" : v) ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  if (move) { scrollTo(0, 0); main.focus({preventScroll: true}); }
}
function status() {
  const t = feed.last_success, late = t && Date.now() - new Date(t) > 3 * 36e5;
  $("#status").textContent = !t ? "Updates did not load" : !feed.hourly ? `Preview, collected ${ago(t)}` : late ? `Updated ${ago(t)}, refresh delayed` : `Updated ${ago(t)}`;
  $("#status").classList.toggle("late", !t || late);
  $("#sources").hidden = !feed.sources?.length;
  $("#sources ul").innerHTML = (feed.sources || []).map(s => `<li><a href="${link(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)}</a>: ${s.ok ? `${s.items} items read` : "not readable this time"}</li>`).join("");
}
async function load(first) {
  try {
    const r = await fetch("data/updates.json", {cache: "no-cache"}); if (!r.ok) throw 0;
    const n = await r.json(), changed = n.checked !== feed.checked; feed = n;
    const typing = /INPUT|SELECT/.test(document.activeElement?.tagName);
    if (changed && !first) typing ? fill() : draw();
  } catch {}
  status();
}
addEventListener("hashchange", () => { limit = 30; draw(true); });
addEventListener("submit", e => { if (e.target.id === "find") { e.preventDefault(); f.q = $("#home-q").value.trim(); f.kind = f.exam = f.scope = "";
  const found = matches().length; if (!found) { f.eq = f.q; f.q = ""; } location.hash = found ? "updates" : "exams"; } });
addEventListener("input", e => { const id = e.target.id; if (["q", "scope", "exam"].includes(id)) { f[id] = e.target.value; limit = 30; fill(); } if (id === "eq") { f.eq = e.target.value; fill(); } });
addEventListener("click", e => {
  const a = e.target.closest("[data-field]"); if (a) f.eq = a.hash === "#exams" ? a.dataset.field : "";
  const b = e.target.closest("button"); if (!b) return; const d = b.dataset;
  if (d.follow) { follow = follow.includes(d.follow) ? follow.filter(x => x !== d.follow) : [...follow, d.follow];
    try { localStorage.setItem("follow", JSON.stringify(follow)); } catch {}
    const on = follow.includes(d.follow); b.setAttribute("aria-pressed", on); if (!b.classList.contains("star")) b.textContent = on ? "Following" : "Follow"; }
  if ("set" in d) { f.kind = d.set; limit = 30; b.parentNode.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); fill(); }
  if ("home" in d) { homeKind = d.home; b.parentNode.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); fill(); }
  if (d.all) { Object.assign(f, {q: "", kind: "", scope: "", exam: d.all}); location.hash = "updates"; }
  if ("more" in d) { limit += 30; fill(); }
});
addEventListener("claude:export", e => { if ($("#results")) e.detail.setRows("#results", matches().map(i => ({Type: KINDS[i.kind], Title: i.title, Exam: byId[i.exam]?.name, Date: i.date || "", Source: i.source, Link: i.url}))); });
document.addEventListener("visibilitychange", () => { if (!document.hidden && cat) load(); });
(async () => {
  try { cat = await (await fetch("data/catalogue.json", {cache: "no-cache"})).json(); }
  catch { $("#status").textContent = "The site could not load its exam list. Check your connection and reload."; return; }
  cat.exams.forEach(e => byId[e.id] = e);
  await load(true); draw(); setInterval(load, 3e5); setInterval(status, 6e4);
})();
}
