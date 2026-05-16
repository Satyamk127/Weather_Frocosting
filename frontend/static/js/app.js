const state = {
  city: null,
  season: null,
  date: null,
  days: 7,
  metadata: null,
  map: null,
  mapLayer: null,
  markerByCity: {},
  lastMapPayload: null,
};

function $(id) {
  return document.getElementById(id);
}

function fmtTemp(v) {
  return `${Number(v).toFixed(1)}°C`;
}

function fmtPct(v) {
  return `${Number(v).toFixed(1)}%`;
}

function badgeClass(level) {
  if (level === "danger") return "danger";
  if (level === "warning") return "warning";
  return "normal";
}

async function fetchJson(url) {
  const res = await fetch(url);
  if (!res.ok) {
    let body = "";
    try {
      body = await res.text();
    } catch {
      body = "";
    }
    throw new Error(`HTTP ${res.status} ${res.statusText} ${body}`);
  }
  return res.json();
}

function setOptions(selectEl, options, selected) {
  selectEl.innerHTML = "";
  for (const opt of options) {
    const o = document.createElement("option");
    o.value = opt;
    o.textContent = opt;
    if (opt === selected) o.selected = true;
    selectEl.appendChild(o);
  }
}

function buildQuery(params) {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v === null || v === undefined || v === "") continue;
    qs.set(k, String(v));
  }
  return qs.toString();
}

function setCityFromSearch(cityRaw) {
  const city = String(cityRaw || "").trim();
  if (!city) return;

  const metaCities = state.metadata?.cities || [];
  const match = metaCities.find((c) => c.toLowerCase() === city.toLowerCase()) || null;
  if (!match) {
    alert(`City not found: ${city}`);
    return;
  }

  state.city = match;
  $("citySelect").value = match;

  // Highlight in grid immediately; dashboard reload will also re-render map.
  if (state.map && state.markerByCity[match]) {
    const marker = state.markerByCity[match];
    const latlng = marker.getLatLng?.();
    if (latlng) state.map.setView(latlng, Math.max(state.map.getZoom(), 6), { animate: true });
    if (marker.openPopup) marker.openPopup();
  }

  loadDashboard();
}

function renderTrendChart(svgEl, labels, temps, rains) {
  const W = 900;
  const H = 280;
  svgEl.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svgEl.innerHTML = "";

  const pad = { l: 48, r: 16, t: 18, b: 36 };
  const innerW = W - pad.l - pad.r;
  const innerH = H - pad.t - pad.b;

  const tempMin = Math.min(...temps);
  const tempMax = Math.max(...temps);
  const rainMin = 0;
  const rainMax = 100;

  const x = (i) => pad.l + (i * innerW) / Math.max(1, labels.length - 1);
  const yTemp = (v) =>
    pad.t + (1 - (v - tempMin) / Math.max(0.001, tempMax - tempMin)) * innerH;
  const yRain = (v) =>
    pad.t + (1 - (v - rainMin) / (rainMax - rainMin)) * innerH;

  const grid = document.createElementNS("http://www.w3.org/2000/svg", "g");
  grid.setAttribute("opacity", "0.5");
  for (let i = 0; i <= 4; i++) {
    const yy = pad.t + (i * innerH) / 4;
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", pad.l);
    line.setAttribute("x2", W - pad.r);
    line.setAttribute("y1", yy);
    line.setAttribute("y2", yy);
    line.setAttribute("stroke", "rgba(255,255,255,0.10)");
    grid.appendChild(line);
  }
  svgEl.appendChild(grid);

  const mkPath = (vals, yFn) => {
    let d = "";
    for (let i = 0; i < vals.length; i++) {
      const cmd = i === 0 ? "M" : "L";
      d += `${cmd} ${x(i).toFixed(2)} ${yFn(vals[i]).toFixed(2)} `;
    }
    return d.trim();
  };

  const pathTemp = document.createElementNS("http://www.w3.org/2000/svg", "path");
  pathTemp.setAttribute("d", mkPath(temps, yTemp));
  pathTemp.setAttribute("fill", "none");
  pathTemp.setAttribute("stroke", "#00d4ff");
  pathTemp.setAttribute("stroke-width", "3");
  pathTemp.setAttribute("stroke-linecap", "round");
  pathTemp.setAttribute("stroke-linejoin", "round");
  svgEl.appendChild(pathTemp);

  const pathRain = document.createElementNS("http://www.w3.org/2000/svg", "path");
  pathRain.setAttribute("d", mkPath(rains, yRain));
  pathRain.setAttribute("fill", "none");
  pathRain.setAttribute("stroke", "#7c5cff");
  pathRain.setAttribute("stroke-width", "3");
  pathRain.setAttribute("stroke-linecap", "round");
  pathRain.setAttribute("stroke-linejoin", "round");
  pathRain.setAttribute("opacity", "0.9");
  svgEl.appendChild(pathRain);

  // X labels (every 2nd)
  const xlab = document.createElementNS("http://www.w3.org/2000/svg", "g");
  xlab.setAttribute("fill", "rgba(255,255,255,0.65)");
  xlab.setAttribute("font-size", "11");
  for (let i = 0; i < labels.length; i++) {
    if (i % 2 !== 0 && labels.length > 7) continue;
    const t = document.createElementNS("http://www.w3.org/2000/svg", "text");
    t.textContent = labels[i].slice(5);
    t.setAttribute("x", x(i));
    t.setAttribute("y", H - 14);
    t.setAttribute("text-anchor", "middle");
    xlab.appendChild(t);
  }
  svgEl.appendChild(xlab);
}

function renderTable(rows) {
  const body = $("forecastTable");
  body.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.date}</td>
      <td>${Number(r.predicted_avg_temp).toFixed(1)}</td>
      <td>${Number(r.predicted_rainfall_probability).toFixed(1)}</td>
    `;
    body.appendChild(tr);
  }
}

function renderMap(mapPayload) {
  const wrap = $("cityMap");
  wrap.innerHTML = "";

  // Leaflet map (advanced)
  if (window.L) {
    if (!state.map) {
      state.map = L.map("leafletMap", {
        zoomControl: true,
        scrollWheelZoom: false,
      }).setView([22.5, 79.0], 4);

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18,
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(state.map);

      state.mapLayer = L.layerGroup().addTo(state.map);
    }

    state.mapLayer.clearLayers();
    state.markerByCity = {};
    state.lastMapPayload = mapPayload;
    for (const card of mapPayload.cards) {
      if (card.lat == null || card.lon == null) continue;
      const level = card.alert_level;
      const color = level === "danger" ? "#ff4d6d" : level === "warning" ? "#ffb020" : "#2ee59d";

      const marker = L.circleMarker([card.lat, card.lon], {
        radius: card.city === state.city ? 10 : 8,
        color,
        weight: 2,
        fillColor: color,
        fillOpacity: 0.55,
      }).addTo(state.mapLayer);

      const popup = `
        <div style="font-weight:800;margin-bottom:4px">${card.city}</div>
        <div style="font-size:12px;opacity:0.85">Next: ${Number(card.predicted_avg_temp).toFixed(1)}°C · ${Number(
        card.predicted_rainfall_probability
      ).toFixed(1)}%</div>
        <div style="font-size:12px;opacity:0.85">Alert: ${String(card.alert_level).toUpperCase()}</div>
      `;
      marker.bindPopup(popup);
      marker.on("click", () => {
        state.city = card.city;
        $("citySelect").value = card.city;
        loadDashboard();
      });
      state.markerByCity[card.city] = marker;
    }

    // Keep selected city visually active and centered (if user searched/changed city)
    if (state.city && state.markerByCity[state.city]) {
      const marker = state.markerByCity[state.city];
      const latlng = marker.getLatLng?.();
      if (latlng) state.map.setView(latlng, Math.max(state.map.getZoom(), 5), { animate: false });
    }
  }

  for (const card of mapPayload.cards) {
    const el = document.createElement("div");
    el.className = "city-card" + (card.city === state.city ? " active" : "");
    el.innerHTML = `
      <div class="row">
        <div style="font-weight:800">${card.city}</div>
        <div class="badge ${badgeClass(card.alert_level)}">${card.alert_level.toUpperCase()}</div>
      </div>
      <div class="meta">
        <div>Now: ${Number(card.current_avg_temp).toFixed(1)}°C</div>
        <div>Next: ${Number(card.predicted_avg_temp).toFixed(1)}°C · ${Number(card.predicted_rainfall_probability).toFixed(1)}%</div>
      </div>
    `;
    el.addEventListener("click", () => {
      state.city = card.city;
      $("citySelect").value = card.city;
      loadDashboard();
    });
    wrap.appendChild(el);
  }
}

function applyDashboard(payload) {
  $("kCurrentTemp").textContent = fmtTemp(payload.current.avg_temp);
  $("kCurrentDate").textContent = payload.current.date;
  $("kPredTemp").textContent = fmtTemp(payload.kpis.predicted_avg_temp_next_day);
  $("kPredRain").textContent = fmtPct(payload.kpis.predicted_rainfall_probability_next_day);
  $("kAlert").textContent = payload.kpis.alert_level.toUpperCase();
  $("alertCard").setAttribute("data-level", payload.kpis.alert_level);

  const m = payload.model_metrics;
  $("mTemp").textContent = `MAE ${m.temperature.mae} · R² ${m.temperature.r2}`;
  $("mRain").textContent = `MAE ${m.rainfall_probability.mae} · R² ${m.rainfall_probability.r2}`;

  renderTrendChart(
    $("trendChart"),
    payload.trend.labels,
    payload.trend.predicted_avg_temp,
    payload.trend.predicted_rainfall_probability
  );

  renderTable(payload.forecast_table);
  renderMap(payload.map);
}

async function loadMetadata() {
  const meta = await fetchJson("/api/metadata");
  state.metadata = meta;

  const city = meta.cities[0];
  const season = meta.seasons.includes("Monsoon") ? "Monsoon" : meta.seasons[0];
  state.city = state.city || city;
  state.season = state.season || season;

  setOptions($("citySelect"), meta.cities, state.city);
  setOptions($("seasonSelect"), meta.seasons, state.season);

  const maxDate = meta.date_range.max;
  $("dateInput").value = maxDate;
  $("dateInput").min = meta.date_range.min;
  $("dateInput").max = meta.date_range.max;

  // Populate map search datalist
  const list = $("cityList");
  if (list) {
    list.innerHTML = "";
    for (const c of meta.cities) {
      const o = document.createElement("option");
      o.value = c;
      list.appendChild(o);
    }
  }
}

async function loadDashboard() {
  state.city = $("citySelect").value;
  state.season = $("seasonSelect").value;
  state.date = $("dateInput").value || null;
  state.days = Number($("daysSelect").value || "7");

  const qs = buildQuery({ city: state.city, season: state.season, date: state.date, days: state.days });
  const payload = await fetchJson(`/api/dashboard?${qs}`);
  applyDashboard(payload);
}

function wireUI() {
  $("btnApply").addEventListener("click", () => loadDashboard());
  $("btnRefresh").addEventListener("click", async () => {
    await loadMetadata();
    await loadDashboard();
  });
  $("citySelect").addEventListener("change", () => loadDashboard());
  $("seasonSelect").addEventListener("change", () => loadDashboard());

  const search = $("mapCitySearch");
  const btn = $("btnMapSearch");
  if (search && btn) {
    btn.addEventListener("click", () => setCityFromSearch(search.value));
    search.addEventListener("keydown", (e) => {
      if (e.key === "Enter") setCityFromSearch(search.value);
    });
  }
}

async function main() {
  wireUI();
  await loadMetadata();
  await loadDashboard();
}

main().catch((e) => {
  console.error(e);
  alert(`Failed to load dashboard: ${e.message}`);
});
