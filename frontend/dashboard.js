const state = {
  data: null,
  sortKey: "User_ID",
  sortDesc: false,
  filtersInitialized: false,
};

const COLORS = {
  grid: "#293654",
  text: "#94a3b8",
  bright: "#f1f5f9",
  cyan: "#38bdf8",
  emerald: "#10b981",
  amber: "#f59e0b",
  rose: "#f43f5e",
  violet: "#a855f7",
};

function getSelectedFilters() {
  return {
    occupation: document.getElementById("occupationFilter").value,
    game_type: document.getElementById("gameTypeFilter").value,
    gaming_time: document.getElementById("gamingTimeFilter").value,
    impact: document.getElementById("impactFilter").value,
  };
}

function populateSelect(selectId, options, allLabel) {
  const select = document.getElementById(selectId);
  const current = select.value;
  select.innerHTML = `<option value="All">${allLabel}</option>`;
  for (const item of options) {
    const opt = document.createElement("option");
    opt.value = item;
    opt.textContent = item;
    select.appendChild(opt);
  }
  if (options.includes(current)) {
    select.value = current;
  }
}

async function fetchDashboard() {
  const statusBadge = document.getElementById("statusBadge");
  try {
    const qs = new URLSearchParams(getSelectedFilters()).toString();
    const res = await fetch(`/api/dashboard?${qs}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.data = data;

    if (!state.filtersInitialized && data.filters) {
      populateSelect("occupationFilter", data.filters.occupations, "All Occupations");
      populateSelect("gameTypeFilter", data.filters.game_types, "All Game Types");
      populateSelect("gamingTimeFilter", data.filters.gaming_times, "All Time Slots");
      populateSelect("impactFilter", data.filters.performance_impacts, "All Impacts");
      state.filtersInitialized = true;
    }

    statusBadge.textContent = "Analysis Ready";
    statusBadge.classList.remove("error");
    renderAll(data);
  } catch (err) {
    console.error("Failed to fetch dashboard:", err);
    statusBadge.textContent = "API Offline";
    statusBadge.classList.add("error");
  }
}

function renderAll(data) {
  if (data.scope_note) {
    document.getElementById("scopeNote").textContent = data.scope_note;
  }
  renderKPIs(data.overview);
  renderGamingSleepChart(data.records || []);
  renderScatterChart(data.records || []);
  renderProductivityChart(data.relationships?.by_gaming_bracket || []);
  renderImpactChart(data.relationships?.by_impact || []);
  renderProblems(data.problem_statements || []);
  renderCorrelations(data.relationships?.correlations || []);
  renderStatsTable(data.numeric_summary || []);
  renderRecordsTable(data.records || []);
}

function renderKPIs(kpi) {
  document.getElementById("kpiRecords").textContent = `${kpi.selected_records} / 1,000`;
  document.getElementById("kpiDailyGaming").textContent = `${kpi.avg_daily_gaming_hours.toFixed(2)} hrs`;
  document.getElementById("kpiWeeklyGaming").textContent = `Weekly: ${kpi.avg_weekly_gaming_hours.toFixed(1)} hrs`;
  document.getElementById("kpiSleep").textContent = `${kpi.avg_sleep_hours.toFixed(2)} hrs`;
  document.getElementById("kpiFocus").textContent = `${kpi.avg_focus_level.toFixed(1)} / 10`;
  document.getElementById("kpiStress").textContent = `Avg Stress: ${kpi.avg_stress_level.toFixed(1)} / 10`;
  document.getElementById("kpiProductivity").textContent = `${kpi.avg_productivity.toFixed(1)}`;
  document.getElementById("kpiScore").textContent = `Avg Score: ${kpi.avg_score.toFixed(1)}`;
}

function setupCanvas(canvasId) {
  const canvas = document.getElementById(canvasId);
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  return { canvas, ctx, w: canvas.width, h: canvas.height };
}

function drawGrid(ctx, pad, w, h, steps = 4) {
  ctx.strokeStyle = COLORS.grid;
  ctx.lineWidth = 1;
  ctx.setLineDash([4, 4]);
  for (let i = 0; i <= steps; i++) {
    const y = pad.top + ((h - pad.top - pad.bottom) * i) / steps;
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(w - pad.right, y);
    ctx.stroke();
  }
  ctx.setLineDash([]);
}

function renderGamingSleepChart(records) {
  const { ctx, w, h } = setupCanvas("gamingSleepChart");
  if (!records.length) return;

  const pad = { top: 22, right: 24, bottom: 42, left: 38 };
  drawGrid(ctx, pad, w, h);

  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;
  const groupW = plotW / records.length;
  const barW = Math.min(20, groupW * 0.34);
  const maxHrs = 9.5;

  records.forEach((r, idx) => {
    const cx = pad.left + idx * groupW + groupW / 2;
    const hGame = (r.Daily_Gaming_Hours / maxHrs) * plotH;
    const hSleep = (r.Sleep_Hours / maxHrs) * plotH;

    ctx.fillStyle = COLORS.cyan;
    ctx.fillRect(cx - barW - 2, pad.top + plotH - hGame, barW, hGame);

    ctx.fillStyle = COLORS.emerald;
    ctx.fillRect(cx + 2, pad.top + plotH - hSleep, barW, hSleep);

    ctx.fillStyle = COLORS.text;
    ctx.font = "10px Segoe UI, sans-serif";
    ctx.fillText(r.User_ID, cx - 15, h - 16);
  });
}

function renderScatterChart(records) {
  const { ctx, w, h } = setupCanvas("scatterChart");
  if (!records.length) return;

  const pad = { top: 22, right: 32, bottom: 42, left: 44 };
  drawGrid(ctx, pad, w, h);

  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;
  const minX = 0.5;
  const maxX = 6.0;
  const minY = 45;
  const maxY = 100;

  ctx.fillStyle = COLORS.text;
  ctx.font = "10px Segoe UI, sans-serif";
  for (let i = 0; i <= 4; i++) {
    const val = maxY - ((maxY - minY) * i) / 4;
    ctx.fillText(val.toFixed(0), 10, pad.top + (plotH * i) / 4 + 4);
  }
  for (let xVal = 1; xVal <= 5; xVal++) {
    const px = pad.left + ((xVal - minX) / (maxX - minX)) * plotW;
    ctx.fillText(`${xVal}h`, px - 8, h - 16);
  }

  const colorMap = {
    Positive: COLORS.emerald,
    Neutral: COLORS.amber,
    Negative: COLORS.rose,
  };

  records.forEach((r) => {
    const px = pad.left + ((r.Daily_Gaming_Hours - minX) / (maxX - minX)) * plotW;
    const py = pad.top + plotH * (1 - (r.Academic_or_Work_Score - minY) / (maxY - minY));
    ctx.fillStyle = colorMap[r.Performance_Impact] || COLORS.cyan;
    ctx.beginPath();
    ctx.arc(px, py, 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = COLORS.bright;
    ctx.font = "10px Segoe UI, sans-serif";
    ctx.fillText(r.User_ID, px + 8, py + 3);
  });
}

function renderProductivityChart(rows) {
  const { ctx, w, h } = setupCanvas("productivityChart");
  if (!rows.length) return;

  const pad = { top: 22, right: 44, bottom: 42, left: 42 };
  drawGrid(ctx, pad, w, h);

  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;
  const groupW = plotW / rows.length;
  const barW = Math.min(54, groupW * 0.42);
  const maxHrs = 6.5;

  rows.forEach((r, idx) => {
    const cx = pad.left + idx * groupW + groupW / 2;
    const barH = (r.avg_productivity / 100) * plotH;

    ctx.fillStyle = COLORS.violet;
    ctx.fillRect(cx - barW / 2, pad.top + plotH - barH, barW, barH);

    ctx.fillStyle = COLORS.bright;
    ctx.font = "11px Segoe UI, sans-serif";
    ctx.fillText(`${r.avg_productivity.toFixed(1)}`, cx - 14, pad.top + plotH - barH - 6);

    ctx.fillStyle = COLORS.text;
    ctx.font = "10px Segoe UI, sans-serif";
    ctx.fillText(r.Gaming_Bracket.split(" ")[0], cx - 22, h - 16);
  });

  ctx.strokeStyle = COLORS.amber;
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  rows.forEach((r, idx) => {
    const cx = pad.left + idx * groupW + groupW / 2;
    const y = pad.top + plotH * (1 - r.avg_daily_hours / maxHrs);
    if (idx === 0) ctx.moveTo(cx, y);
    else ctx.lineTo(cx, y);
  });
  ctx.stroke();

  rows.forEach((r, idx) => {
    const cx = pad.left + idx * groupW + groupW / 2;
    const y = pad.top + plotH * (1 - r.avg_daily_hours / maxHrs);
    ctx.fillStyle = COLORS.amber;
    ctx.beginPath();
    ctx.arc(cx, y, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillText(`${r.avg_daily_hours.toFixed(1)}h`, cx + 6, y - 6);
  });
}

function renderImpactChart(rows) {
  const { ctx, w, h } = setupCanvas("impactChart");
  if (!rows.length) return;

  const pad = { top: 24, right: 28, bottom: 42, left: 42 };
  drawGrid(ctx, pad, w, h);

  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;
  const groupW = plotW / rows.length;
  const barW = Math.min(58, groupW * 0.45);
  const maxUsers = Math.max(5, ...rows.map((r) => r.users + 1));

  const colorMap = {
    Positive: COLORS.emerald,
    Neutral: COLORS.amber,
    Negative: COLORS.rose,
  };

  rows.forEach((r, idx) => {
    const cx = pad.left + idx * groupW + groupW / 2;
    const barH = (r.users / maxUsers) * plotH;

    ctx.fillStyle = colorMap[r.Performance_Impact] || COLORS.cyan;
    ctx.fillRect(cx - barW / 2, pad.top + plotH - barH, barW, barH);

    ctx.fillStyle = COLORS.bright;
    ctx.font = "11px Segoe UI, sans-serif";
    ctx.fillText(`${r.users} users (${r.avg_daily_gaming.toFixed(2)}h)`, cx - 38, pad.top + plotH - barH - 7);

    ctx.fillStyle = COLORS.text;
    ctx.fillText(r.Performance_Impact, cx - 24, h - 16);
  });
}

function renderProblems(items) {
  const grid = document.getElementById("questionsGrid");
  grid.innerHTML = "";
  for (const p of items) {
    const card = document.createElement("div");
    card.className = "question-item";
    card.innerHTML = `
      <div class="question-title">${p.id}. ${p.statement}</div>
      <p class="question-answer">${p.result}</p>
    `;
    grid.appendChild(card);
  }
}

function renderCorrelations(items) {
  const grid = document.getElementById("correlationGrid");
  grid.innerHTML = "";
  for (const item of items) {
    const isPos = item.correlation >= 0;
    const card = document.createElement("div");
    card.className = "insight-item";
    card.innerHTML = `
      <div class="insight-top">
        <span class="insight-pair">${item.pair}</span>
        <span class="corr-pill ${isPos ? "corr-pos" : "corr-neg"}">r = ${item.correlation.toFixed(3)}</span>
      </div>
      <p class="insight-desc">${item.interpretation}</p>
    `;
    grid.appendChild(card);
  }
}

function renderStatsTable(rows) {
  const tbody = document.querySelector("#statsTable tbody");
  tbody.innerHTML = "";
  for (const r of rows) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${r.metric}</strong></td>
      <td>${r.count}</td>
      <td>${r.mean.toFixed(2)}</td>
      <td>${r.median.toFixed(2)}</td>
      <td>${r.std.toFixed(2)}</td>
      <td>${r.min.toFixed(2)}</td>
      <td>${r.max.toFixed(2)}</td>
    `;
    tbody.appendChild(tr);
  }
}

function badgeClass(value) {
  if (value === "Positive") return "pill pill-good";
  if (value === "Neutral") return "pill pill-mid";
  return "pill pill-bad";
}

function renderRecordsTable(rows) {
  const tbody = document.querySelector("#recordsTable tbody");
  tbody.innerHTML = "";
  const sorted = [...rows].sort((a, b) => {
    const va = a[state.sortKey];
    const vb = b[state.sortKey];
    if (typeof va === "string") {
      return state.sortDesc ? vb.localeCompare(va) : va.localeCompare(vb);
    }
    return state.sortDesc ? vb - va : va - vb;
  });

  for (const r of sorted) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${r.User_ID}</strong></td>
      <td>${r.Age}</td>
      <td>${r.Gender}</td>
      <td>${r.Occupation}</td>
      <td>${r.Game_Type}</td>
      <td>${r.Daily_Gaming_Hours.toFixed(1)}</td>
      <td>${r.Weekly_Gaming_Hours.toFixed(1)}</td>
      <td>${r.Primary_Gaming_Time}</td>
      <td>${r.Sleep_Hours.toFixed(1)}</td>
      <td>${r.Stress_Level}</td>
      <td>${r.Focus_Level}</td>
      <td>${r.Academic_or_Work_Score.toFixed(0)}</td>
      <td><strong>${r.Productivity_Level}</strong></td>
      <td><span class="${badgeClass(r.Performance_Impact)}">${r.Performance_Impact}</span></td>
    `;
    tbody.appendChild(tr);
  }
}

function bindEvents() {
  ["occupationFilter", "gameTypeFilter", "gamingTimeFilter", "impactFilter"].forEach((id) => {
    document.getElementById(id).addEventListener("change", fetchDashboard);
  });

  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    ["occupationFilter", "gameTypeFilter", "gamingTimeFilter", "impactFilter"].forEach((id) => {
      document.getElementById(id).value = "All";
    });
    fetchDashboard();
  });

  document.getElementById("refreshPipelineBtn").addEventListener("click", async () => {
    const btn = document.getElementById("refreshPipelineBtn");
    btn.disabled = true;
    btn.textContent = "Refreshing...";
    try {
      await fetch("/api/pipeline/refresh", { method: "POST" });
      await fetchDashboard();
      document.querySelectorAll("#chartGallery img").forEach((img) => {
        const base = img.src.split("?")[0];
        img.src = `${base}?t=${Date.now()}`;
      });
    } finally {
      btn.disabled = false;
      btn.textContent = "Refresh Pipeline";
    }
  });

  document.querySelectorAll("#recordsTable th[data-key]").forEach((th) => {
    th.addEventListener("click", () => {
      const key = th.dataset.key;
      if (state.sortKey === key) {
        state.sortDesc = !state.sortDesc;
      } else {
        state.sortKey = key;
        state.sortDesc = false;
      }
      if (state.data) renderRecordsTable(state.data.records);
    });
  });
}

bindEvents();
fetchDashboard();
