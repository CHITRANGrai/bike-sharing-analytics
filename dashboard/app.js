const state = { from: "2011-01-01", to: "2012-12-31", year: "All", season: "All", weather: "All", day: "All", cross: null, search: "", sortKey: "dteday", sortDir: 1 };
let rows = [];
let insights = {};

function theme() {
  const saved = localStorage.getItem("bike-theme") || "light";
  document.documentElement.setAttribute("data-theme", saved);
  const button = document.getElementById("theme");
  if (button) button.textContent = saved === "dark" ? "Light mode" : "Dark mode";
}
function fillSelect(id, values) {
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = ["All", ...values].map((value) => `<option>${value}</option>`).join("");
}
function match(row, ignoreYear) {
  if (row.dteday < state.from || row.dteday > state.to) return false;
  if (!ignoreYear && state.year !== "All" && String(row.year) !== String(state.year)) return false;
  if (state.season !== "All" && row.season_label !== state.season) return false;
  if (state.weather !== "All" && row.weather_label !== state.weather) return false;
  if (state.day !== "All" && row.day_type !== state.day) return false;
  if (state.cross && String(row[state.cross.field]) !== String(state.cross.value)) return false;
  if (state.search && !`${row.dteday} ${row.weather_label} ${row.season_label}`.toLowerCase().includes(state.search)) return false;
  return true;
}
function filtered() { return rows.filter((row) => match(row, false)); }
function sum(list, key) { return list.reduce((total, row) => total + row[key], 0); }
function fmt(value) { return Math.round(value).toLocaleString(); }
function pct(value) { return `${(value * 100).toFixed(1)}%`; }
function renderKpis(list) {
  const host = document.getElementById("kpis");
  if (!host) return;
  const rides = sum(list, "cnt");
  const casual = sum(list, "casual");
  const year2012 = rows.filter((row) => row.year === 2012 && match(row, true));
  const year2011 = rows.filter((row) => row.year === 2011 && match(row, true));
  const yoy = sum(year2011, "cnt") ? sum(year2012, "cnt") / sum(year2011, "cnt") - 1 : 0;
  const sign = yoy >= 0 ? "+" : "";
  const items = [
    ["Rides", fmt(rides), { text: `2012 vs 2011 ${sign}${(yoy * 100).toFixed(1)}%`, down: yoy < 0 }],
    ["Casual rides", fmt(casual), { text: `Share ${rides ? pct(casual / rides) : "0.0%"}`, down: false }],
    ["Registered rides", fmt(sum(list, "registered")), { text: `Share ${rides ? pct(sum(list, "registered") / rides) : "0.0%"}`, down: false }],
    ["Rides per hour", list.length ? fmt(rides / list.length) : "0", { text: `${list.length.toLocaleString()} hours`, down: false }],
  ];
  host.innerHTML = items.map(([label, value, delta]) => `<article class="card kpi"><div class="label">${label}</div><div class="value">${value}</div><div class="delta ${delta.down ? "down" : ""}">${delta.text}</div></article>`).join("");
}
function plot(id, data, layout) {
  const node = document.getElementById(id);
  if (!node || !window.Plotly) return;
  const dark = document.documentElement.getAttribute("data-theme") === "dark";
  Plotly.react(node, data, { paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)", font: { color: dark ? "#e7f1f3" : "#102a30", family: "Segoe UI" }, margin: { t: 36, r: 16, b: 48, l: 56 }, ...layout }, { displayModeBar: false, responsive: true });
  if (!node.dataset.bound) {
    node.dataset.bound = "1";
    node.on("plotly_click", (event) => {
      const point = event.points && event.points[0];
      if (!point || !node.dataset.field) return;
      const value = node.dataset.axis === "x" ? point.x : point.y;
      if (state.cross && state.cross.field === node.dataset.field && String(state.cross.value) === String(value)) state.cross = null;
      else state.cross = { field: node.dataset.field, value };
      render();
    });
  }
}
function renderCharts(list) {
  const hourNode = document.getElementById("hourChart");
  if (hourNode) {
    const hours = [...Array(24).keys()].map((hour) => {
      const slice = list.filter((row) => row.hr === hour);
      return { hour, avg: slice.length ? sum(slice, "cnt") / slice.length : 0, n: slice.length };
    });
    hourNode.dataset.field = "hr";
    hourNode.dataset.axis = "x";
    plot("hourChart", [{ type: "bar", x: hours.map((item) => item.hour), y: hours.map((item) => item.avg), marker: { color: "#0F4C5C" }, customdata: hours.map((item) => item.n), hovertemplate: "Hour %{x}<br>Average rides %{y:.0f}<br>Hours %{customdata}<extra></extra>" }], { title: "Average rides by hour" });
  }
  const monthNode = document.getElementById("monthChart");
  if (monthNode) {
    const months = [...Array(12).keys()].map((index) => {
      const month = index + 1;
      const slice = list.filter((row) => row.month === month);
      return { month, rides: sum(slice, "cnt") };
    });
    monthNode.dataset.field = "month";
    monthNode.dataset.axis = "x";
    plot("monthChart", [{ type: "bar", x: months.map((item) => item.month), y: months.map((item) => item.rides), marker: { color: "#E36414" }, hovertemplate: "Month %{x}<br>Rides %{y:,}<extra></extra>" }], { title: "Rides by month" });
  }
  const weatherNode = document.getElementById("weatherChart");
  if (weatherNode) {
    const order = ["clear", "mist", "light rain", "heavy rain"];
    const grouped = order.map((name) => {
      const slice = list.filter((row) => row.weather_label === name);
      return { name, avg: slice.length ? sum(slice, "cnt") / slice.length : 0 };
    });
    weatherNode.dataset.field = "weather_label";
    weatherNode.dataset.axis = "x";
    plot("weatherChart", [{ type: "bar", x: grouped.map((item) => item.name), y: grouped.map((item) => item.avg), marker: { color: "#5F0F40" }, hovertemplate: "%{x}<br>Average rides %{y:.0f}<extra></extra>" }], { title: "Average rides by weather" });
  }
  const riderNode = document.getElementById("riderChart");
  if (riderNode) {
    const hours = [...Array(24).keys()];
    riderNode.dataset.field = "hr";
    riderNode.dataset.axis = "x";
    plot("riderChart", [
      { type: "bar", name: "Registered", x: hours, y: hours.map((hour) => sum(list.filter((row) => row.hr === hour), "registered")), marker: { color: "#0F4C5C" } },
      { type: "bar", name: "Casual", x: hours, y: hours.map((hour) => sum(list.filter((row) => row.hr === hour), "casual")), marker: { color: "#E36414" } },
    ], { title: "Rides by hour and rider type", barmode: "stack" });
  }
  const seasonNode = document.getElementById("seasonChart");
  if (seasonNode) {
    const order = ["spring", "summer", "fall", "winter"];
    seasonNode.dataset.field = "season_label";
    seasonNode.dataset.axis = "x";
    plot("seasonChart", [{ type: "bar", x: order, y: order.map((name) => sum(list.filter((row) => row.season_label === name), "cnt")), marker: { color: "#0F6E56" }, hovertemplate: "%{x}<br>Rides %{y:,}<extra></extra>" }], { title: "Rides by season" });
  }
}
function renderInsights() {
  const host = document.getElementById("insights");
  if (!host) return;
  host.innerHTML = `<h2>Key insights</h2>
    <p>The file has ${insights.rows.toLocaleString()} hours and ${fmt(insights.rides)} rentals from 1 January 2011 to 31 December 2012.</p>
    <p>2012 rentals were ${pct(insights.yoy)} above 2011. December 2012 rentals were ${pct(Math.abs(insights.mom))} below November 2012.</p>
    <p>Casual riders were ${pct(insights.casual_share)} of rentals. Their share was ${pct(insights.off_casual_share)} on non-working days and ${pct(insights.work_casual_share)} on working days.</p>
    <p>Clear hours averaged ${insights.clear_avg.toFixed(0)} rides. Light-rain hours averaged ${insights.rain_avg.toFixed(0)}. Hour 17 averaged ${insights.peak_hour_avg.toFixed(0)} rides. A linear model of hour, weather, season and temperature reached a holdout R² of ${insights.model_r2.toFixed(2)}.</p>`;
}
function renderTable(list) {
  const body = document.getElementById("rows");
  if (!body) return;
  const sorted = [...list].sort((a, b) => (a[state.sortKey] < b[state.sortKey] ? -1 : 1) * state.sortDir);
  const page = sorted.slice(0, 250);
  body.innerHTML = page.map((row) => `<tr><td>${row.dteday}</td><td>${row.hr}</td><td>${row.season_label}</td><td>${row.weather_label}</td><td>${row.day_type}</td><td>${row.casual}</td><td>${row.registered}</td><td>${row.cnt}</td></tr>`).join("");
  const count = document.getElementById("count");
  if (count) count.textContent = `${list.length.toLocaleString()} hours. Showing the first ${page.length}.`;
}
function exportCsv() {
  const list = filtered();
  const header = ["dteday", "hr", "season_label", "weather_label", "day_type", "casual", "registered", "cnt"];
  const blob = new Blob([[header.join(",")].concat(list.map((row) => header.map((key) => row[key]).join(","))).join("\n")], { type: "text/csv" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "filtered-hours.csv";
  link.click();
}
function render() {
  const list = filtered();
  const chip = document.getElementById("chip");
  if (chip) {
    if (state.cross) { chip.hidden = false; chip.textContent = `Filtered by ${state.cross.value}. Click it again to clear.`; chip.onclick = () => { state.cross = null; render(); }; }
    else chip.hidden = true;
  }
  renderKpis(list); renderCharts(list); renderInsights(); renderTable(list);
}
function bind() {
  ["year", "season", "weather", "day"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("change", () => { state[id] = el.value; render(); });
  });
  ["from", "to"].forEach((id) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.value = state[id];
    el.addEventListener("change", () => { state[id] = el.value; render(); });
  });
  const search = document.getElementById("search");
  if (search) search.addEventListener("input", () => { state.search = search.value.trim().toLowerCase(); render(); });
  const exportButton = document.getElementById("export");
  if (exportButton) exportButton.addEventListener("click", exportCsv);
  document.querySelectorAll("th[data-key]").forEach((th) => th.addEventListener("click", () => {
    if (state.sortKey === th.dataset.key) state.sortDir *= -1; else { state.sortKey = th.dataset.key; state.sortDir = 1; }
    render();
  }));
  const themeButton = document.getElementById("theme");
  if (themeButton) themeButton.addEventListener("click", () => {
    localStorage.setItem("bike-theme", document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark");
    theme(); render();
  });
}
async function boot() {
  theme();
  const payload = await (await fetch("data/hours.json")).json();
  rows = payload.rows; insights = payload.insights;
  fillSelect("year", [2011, 2012]);
  fillSelect("season", ["spring", "summer", "fall", "winter"]);
  fillSelect("weather", ["clear", "mist", "light rain", "heavy rain"]);
  fillSelect("day", ["working day", "non-working day"]);
  bind();
  document.getElementById("loading").hidden = true;
  document.getElementById("app").hidden = false;
  render();
}
boot();
