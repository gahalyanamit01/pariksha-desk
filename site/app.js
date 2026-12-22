{
const $ = (s, r = document) => r.querySelector(s), main = $("#main");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const link = u => /^https?:\/\//.test(u) ? esc(u) : "#home";
const KINDS = {"notification":"Notification","exam-date":"Exam date","admit-card":"Admit card","answer-key":"Answer key","result":"Result","score-card":"Score card","cut-off":"Cut-off","syllabus":"Syllabus"};
const DAY = 864e5;
let cat, feed = {items: [], sources: []}, byId = {}, follow = [], limit = 30;
const f = {q: "", eq: "", kind: "", exam: "", scope: ""};
try { follow = JSON.parse(localStorage.getItem("follow")) || []; } catch {}

// Dates in the catalogue are calendar days in India.
const today = () => new Date(new Date().toLocaleDateString("en-CA", {timeZone: "Asia/Kolkata"}) + "T00:00Z");
const day = s => new Date(s + "T00:00Z");
const fmt = (s, o) => day(s).toLocaleDateString("en-IN", {day: "numeric", month: "short", timeZone: "UTC", ...o});
const span = d => d.end ? `${fmt(d.start)} to ${fmt(d.end, {year: "numeric"})}` : fmt(d.start, {weekday: "short", year: "numeric"});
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
const itemHtml = ([i, ...more]) => `<li><div class="kind">${KINDS[i.kind] || "Update"}<small>${i.date ? ago(i.date) : "On site now"}</small></div>
<div><a class="t" href="${link(i.url)}" target="_blank" rel="noopener noreferrer">${esc(i.title)}</a>
<div class="meta"><a href="#exam-${esc(i.exam)}">${esc(byId[i.exam]?.name)}</a>, ${i.official ? `official site of ${esc(i.source)}` : `reported by ${esc(i.source)}`}${i.unconfirmed ? ' <span class="warn">Not confirmed yet</span>' : ""}</div>${more.length ? `<details><summary>${more.length} more report${more.length > 1 ? "s" : ""} that day</summary>${more.map(m => `<p><a href="${link(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.title)}</a> <span class="meta">${esc(m.source)}</span></p>`).join("")}</details>` : ""}</div></li>`;
const list = (items, none, n = 40) => items.length ? `<ul class="feed">${fold(items).slice(0, n).map(itemHtml).join("")}</ul>` : `<p class="empty">${none}</p>`;
const star = e => `<button class="star" data-follow="${e.id}" aria-pressed="${follow.includes(e.id)}" aria-label="Follow ${esc(e.name)}" title="Follow"><i class="${follow.includes(e.id) ? "on" : ""}"></i></button>`;
const opts = (rows, v) => rows.map(([a, b]) => `<option value="${esc(a)}"${a === v ? " selected" : ""}>${esc(b)}</option>`).join("");

function weeks(d) {
  const t = today(), a = day(d.start), b = day(d.end || d.start); let h = "";
  for (let w = 0; w < 12; w++) { const s = +t + w * 7 * DAY; h += `<i class="${b >= s && a < s + 7 * DAY ? "on" : ""}"></i>`; }
  return `<div class="weeks" aria-hidden="true">${h}</div>`;
}
const dateRows = ds => ds.map(d => `<div class="when"><b>${span(d)}</b><div><a href="#exam-${d.exam}">${esc(byId[d.exam].name)}</a>: ${esc(d.what)}, ${left(d)}
<div class="meta">${d.certainty === "tentative" ? '<span class="warn">Tentative.</span> ' : ""}<a href="${link(d.source)}" target="_blank" rel="noopener noreferrer">Source</a></div></div></div>`).join("");
const num = v => v == null ? "–" : esc(v);
const CATS = [["UR", "General"], ["EWS", "EWS"], ["OBC", "OBC"], ["SC", "SC"], ["ST", "ST"]];
const cutTable = (rows, named) => `<div class="scroll"><table class="stack"><thead><tr><th>${named ? "Exam and stage" : "Stage"}</th>${CATS.map(c => `<th>${c[1]}</th>`).join("")}<th>Source</th></tr></thead><tbody>${rows.map(r =>
  `<tr><td data-l="Stage"><span>${named ? `<a href="#exam-${r.exam}">${esc(byId[r.exam].name)}</a> ` : ""}${esc(r.year)} ${esc(r.stage)}</span><small>${esc(r.unit)}${r.note ? ". " + esc(r.note) : ""}</small></td>${CATS.map(c => `<td class="n" data-l="${c[1]}">${num(r[c[0]])}</td>`).join("")}<td data-l="Source"><a href="${link(r.source)}" target="_blank" rel="noopener noreferrer">View</a></td></tr>`).join("")}</tbody></table></div>`;

const views = {
  home() {
    const near = upcoming().filter(d => day(d.start) < +today() + 84 * DAY).slice(0, 7), mine = feed.items.filter(i => follow.includes(i.exam));
    return `<section class="hero"><div><h1>Every exam notice, from form to final result</h1>
<p>Notifications, admit cards, answer keys, results, score cards, cut-offs and syllabus for ${cat.exams.length} central and state exams.</p>
<form id="find"><input id="home-q" type="search" placeholder="Search an exam, state or update" aria-label="Search"></form>
<div class="quick">${["upsc-cse", "ssc-cgl", "rrb-ntpc", "ibps-po", "jee-main", "neet-ug", "ctet"].map(x => `<a href="#exam-${x}">${esc(byId[x].name)}</a>`).join("")}</div></div>
<div class="sheet"><h2>The next 12 weeks</h2>${near.length ? `<div class="row head"><span>Each bubble is a week</span><div><span>${fmt(today().toISOString().slice(0, 10))}</span><span>${fmt(new Date(+today() + 77 * DAY).toISOString().slice(0, 10))}</span></div></div>` +
      near.map(d => `<a class="row" href="#exam-${d.exam}"><div><b>${esc(byId[d.exam].name)}</b><span>${fmt(d.start)}${d.end ? " to " + fmt(d.end) : ""}, ${left(d)}${d.certainty === "tentative" ? ", tentative" : ""}</span></div>${weeks(d)}</a>`).join("") : '<p class="empty">No dates listed in this window. See the updates below.</p>'}</div></section>
${follow.length ? `<section class="band"><div class="top"><h2>Exams you follow</h2><a href="#exams">Change</a></div>${list(mine, "Nothing new for the exams you follow.", 8)}</section>` : ""}
<section><div class="top"><h2>Latest updates</h2><a href="#updates">All updates</a></div>
<div class="chips">${Object.entries(KINDS).map(([k, v]) => `<button data-kind="${k}">${v}</button>`).join("")}</div>${list(feed.items.filter(i => !i.unconfirmed), "No updates loaded yet.", 12)}</section>
<section class="band"><div class="top"><h2>Browse by field</h2><a href="#exams">All exams</a></div>${examGroups(cat.exams, 1)}</section>`;
  },
  updates() {
    return `<section><div class="top"><h1>Updates</h1></div><div class="tools">
<input id="q" type="search" value="${esc(f.q)}" placeholder="Search updates" aria-label="Search updates">
<select id="scope" aria-label="Central or state">${opts([["", "All India and states"], ["central", "Central exams"], ...[...new Set(cat.exams.map(e => e.state).filter(Boolean))].sort().map(s => [s, s])], f.scope)}</select>
<select id="exam" aria-label="Exam">${opts([["", "All exams"], ...cat.exams.map(e => [e.id, e.name])], f.exam)}</select></div>
<div class="chips" id="kinds">${[["", "All types"], ...Object.entries(KINDS)].map(([k, v]) => `<button data-set="${k}" aria-pressed="${f.kind === k}">${v}</button>`).join("")}</div><div id="results"></div></section>`;
  },
  exams() {
    return `<section><div class="top"><h1>Exams</h1><p>Fill the bubble beside an exam to follow it on this device.</p></div>
<input id="eq" type="search" placeholder="Search exams, bodies or states" aria-label="Search exams" value="${esc(f.eq)}"><div id="egroups"></div></section>`;
  },
  dates() { return `<section><div class="top"><h1>Key dates</h1><p>Hand-checked list, last reviewed ${fmt(cat.reviewed, {year: "numeric"})}. Newer changes appear in <a href="#updates">updates</a>.</p></div>${dateRows(upcoming()) || '<p class="empty">No upcoming dates listed.</p>'}</section>`; },
  cutoffs() {
    return `<section><div class="top"><h1>Previous cut-offs</h1></div><p>Published figures only, last reviewed ${fmt(cat.reviewed, {year: "numeric"})}. A dash means we have not found a published figure.</p><br>${cutTable(cat.cutoffs, true)}</section>
<section class="band"><h2>Cut-offs in the news</h2><br>${list(feed.items.filter(i => i.kind === "cut-off" && !i.unconfirmed), "No cut-off reports in the current feed.", 20)}</section>`;
  },
  states() {
    return `<section><div class="top"><h1>States and union territories</h1><p>Official recruitment portals, with the exams tracked here.</p></div><div class="cards">${cat.states.map(s => {
      const n = s.name.replace(" (UT)", ""), ex = cat.exams.filter(e => e.state === n);
      return `<div><div><h3>${esc(s.name)}</h3><span>${s.bodies.map(b => `<a href="${link(b.url)}" target="_blank" rel="noopener noreferrer">${esc(b.name)}</a>`).join("<br>")}</span>${ex.length ? `<span>Tracked: ${ex.map(e => `<a href="#exam-${e.id}">${esc(e.name)}</a>`).join(", ")}</span>` : ""}</div></div>`; }).join("")}</div></section>`;
  },
  exam(id) {
    const e = byId[id]; if (!e) return `<section><h1>Exam not found</h1><p><a href="#exams">See all exams</a></p></section>`;
    const its = feed.items.filter(i => i.exam === id), ds = upcoming().filter(d => d.exam === id), cs = cat.cutoffs.filter(c => c.exam === id);
    return `<section class="hero"><div><h1>${esc(e.name)}</h1><p>${esc(e.full)}, conducted by ${esc(e.by)}${e.state ? ", " + esc(e.state) : ""}.</p>
<div class="act"><a href="${link(e.site)}" target="_blank" rel="noopener noreferrer">Open official site</a><button data-follow="${e.id}" aria-pressed="${follow.includes(e.id)}">${follow.includes(e.id) ? "Following" : "Follow"}</button></div></div>
<div class="sheet"><h2>How selection works</h2><ol class="steps">${e.stages.map(s => `<li><i class="on"></i>${esc(s)}</li>`).join("")}</ol><dl><dt>Who can apply</dt><dd>${esc(e.who)}. Relaxations are set in each notification.</dd></dl></div></section>
<section><h2>Latest</h2><br>${list(its, `No updates for ${esc(e.name)} in the last few weeks. Check the official site.`)}</section>
<section class="band two"><div><h2>Syllabus outline</h2><dl>${e.syllabus.map(s => `<dt>${esc(s.paper)}</dt><dd>${esc(s.topics)}</dd>`).join("")}</dl><br><p class="meta">Outline only. The syllabus in the current notification is final.</p></div>
<div><h2>Key dates</h2><br>${dateRows(ds) || '<p class="empty">No confirmed dates listed.</p>'}</div></section>
<section><h2>Previous cut-offs</h2><br>${cs.length ? cutTable(cs) : `<p class="empty">No published figures added yet. Cut-off reports appear under Latest; the official list is on the <a href="${link(e.site)}" target="_blank" rel="noopener noreferrer">${esc(e.by)} site</a>.</p>`}</section>`;
  }
};
function examGroups(rows, brief) {
  const g = Object.groupBy ? Object.groupBy(rows, e => e.state ? "State exams" : e.cat) : rows.reduce((a, e) => ((a[e.state ? "State exams" : e.cat] ??= []).push(e), a), {});
  if (brief) return `<div class="cards">${Object.entries(g).map(([k, v]) => `<div${k === "State exams" ? ' class="wide"' : ""}><div><h3>${k}</h3><span>${v.map(e => `<a href="#exam-${e.id}">${esc(e.name)}</a>`).join(", ")}</span></div></div>`).join("")}</div>`;
  return Object.entries(g).map(([k, v]) => `<div class="group"><h2>${k}</h2><div class="cards">${v.map(e => `<div><div><a href="#exam-${e.id}">${esc(e.name)}</a><span>${esc(e.full)}</span></div>${star(e)}</div>`).join("")}</div></div>`).join("") || '<p class="empty">No exam matches. Try a shorter word, or look under <a href="#states">States</a>.</p>';
}
const has = (text, q) => q.toLowerCase().split(/\s+/).every(w => text.toLowerCase().includes(w));
function matches() {
  return feed.items.filter(i => { const e = byId[i.exam] || {};
    return (!f.kind || i.kind === f.kind) && (!f.exam || i.exam === f.exam) && (!f.scope || e.scope === f.scope || e.state === f.scope) && has(`${i.title} ${e.name} ${e.full} ${e.state || ""} ${e.by} ${KINDS[i.kind]}`, f.q); });
}
function fill() {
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
  $("#status").textContent = !t ? "Updates could not be loaded. Reload the page, or use the official links on each exam page."
    : !feed.hourly ? `Preview copy, collected ${ago(t)}. Hourly refresh begins once the site is hosted.`
    : late ? `Last refreshed ${ago(t)}. The hourly refresh is running late, so check official sites for anything urgent.` : `Refreshed ${ago(t)}. Checked every hour.`;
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
  const b = e.target.closest("button"); if (!b) return; const d = b.dataset;
  if (d.follow) { follow = follow.includes(d.follow) ? follow.filter(x => x !== d.follow) : [...follow, d.follow];
    try { localStorage.setItem("follow", JSON.stringify(follow)); } catch {}
    const on = follow.includes(d.follow); b.setAttribute("aria-pressed", on); $("i", b) ? $("i", b).classList.toggle("on", on) : b.textContent = on ? "Following" : "Follow"; }
  if ("set" in d) { f.kind = d.set; limit = 30; b.parentNode.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); fill(); }
  if (d.kind) { Object.assign(f, {q: "", exam: "", scope: "", kind: d.kind}); location.hash = "updates"; }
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
