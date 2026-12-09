const state = {
  crew: null,
  selectedPresetId: null,
  activeJob: null,
  activeTab: "final",
  eventSource: null,
  muted: localStorage.getItem("craft_muted") === "true",
  worldTime: localStorage.getItem("craft_world_time") === "night" ? "night" : "day",
  audioCtx: null,
  lastInput: "",
};

const els = {
  statVisits: document.getElementById("stat-visits"),
  statRequests: document.getElementById("stat-requests"),
  communityList: document.getElementById("community-list"),
  worldTimeBtn: document.getElementById("world-time-btn"),
  muteBtn: document.getElementById("mute-btn"),
  settingsToggleBtn: document.getElementById("settings-toggle-btn"),
  mobileMenuBtn: document.getElementById("mobile-menu-btn"),
  mobileTimeBtn: document.getElementById("mobile-time-btn"),
  mobileMuteBtn: document.getElementById("mobile-mute-btn"),
  settingsPanel: document.getElementById("settings-panel"),
  modelSelect: document.getElementById("model-select"),
  customModelInput: document.getElementById("custom-model-input"),
  apiKeyInput: document.getElementById("api-key-input"),

  craftingView: document.getElementById("crafting-view"),
  buildView: document.getElementById("build-view"),
  userInput: document.getElementById("user-input"),
  errorBanner: document.getElementById("error-banner"),
  clearBtn: document.getElementById("clear-btn"),
  runBtn: document.getElementById("run-btn"),
  runBtnText: document.getElementById("run-btn-text"),

  backToCraftBtn: document.getElementById("back-to-craft-btn"),
  recraftBtn: document.getElementById("recraft-btn"),
  runStatusBadge: document.getElementById("run-status-badge"),
  xpBar: document.getElementById("xp-bar"),
  xpStageText: document.getElementById("xp-stage-text"),
  xpPercentText: document.getElementById("xp-percent-text"),
  buildErrorBox: document.getElementById("build-error-box"),
  buildErrorMsg: document.getElementById("build-error-msg"),
  retryBtn: document.getElementById("retry-btn"),

  outputTabs: document.getElementById("output-tabs"),
  outputBody: document.getElementById("output-body"),
  copyBtn: document.getElementById("copy-btn"),
  downloadBtn: document.getElementById("download-btn"),

  presetsGrid: document.getElementById("presets-grid"),
  tooltip: document.getElementById("hotbar-tooltip"),
  tooltipTitle: document.getElementById("tooltip-title"),
  tooltipMode: document.getElementById("tooltip-mode"),
  tooltipDesc: document.getElementById("tooltip-desc"),

  achievementToast: document.getElementById("achievement-toast"),
  achievementPlayBtn: document.getElementById("achievement-play-btn"),
  playModal: document.getElementById("play-modal"),
  gameIframe: document.getElementById("game-iframe"),
  liveLinkAnchor: document.getElementById("live-link-anchor"),
  copyLinkBtn: document.getElementById("copy-link-btn"),
  openGameBtn: document.getElementById("open-game-btn"),
  closeModalBtn: document.getElementById("close-modal-btn"),
};

/* ==========================================================================
   ORIGINAL 16x16 PIXEL ART ICONS & BLOCKY WORKERS
   ========================================================================== */

const PIXEL_ICONS = {
  brick_breaker: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="1" y="2" width="4" height="2" fill="#ef4444"/>
      <rect x="6" y="2" width="4" height="2" fill="#facc15"/>
      <rect x="11" y="2" width="4" height="2" fill="#38bdf8"/>
      <rect x="1" y="5" width="4" height="2" fill="#22c55e"/>
      <rect x="6" y="5" width="4" height="2" fill="#a855f7"/>
      <rect x="11" y="5" width="4" height="2" fill="#f97316"/>
      <rect x="8" y="9" width="2" height="2" fill="#ffffff"/>
      <rect x="4" y="13" width="8" height="2" fill="#e2e8f0"/>
    </svg>`,
  flappy_bird: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="10" y="1" width="4" height="4" fill="#22c55e"/>
      <rect x="9" y="4" width="6" height="2" fill="#4ade80"/>
      <rect x="10" y="11" width="4" height="4" fill="#22c55e"/>
      <rect x="9" y="10" width="6" height="2" fill="#4ade80"/>
      <rect x="3" y="6" width="5" height="4" fill="#facc15"/>
      <rect x="4" y="7" width="2" height="2" fill="#fef08a"/>
      <rect x="7" y="6" width="1" height="1" fill="#111827"/>
      <rect x="8" y="8" width="2" height="1" fill="#f97316"/>
    </svg>`,
  tic_tac_toe: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="5" y="1" width="1" height="14" fill="#a8a29e"/>
      <rect x="10" y="1" width="1" height="14" fill="#a8a29e"/>
      <rect x="1" y="5" width="14" height="1" fill="#a8a29e"/>
      <rect x="1" y="10" width="14" height="1" fill="#a8a29e"/>
      <rect x="2" y="2" width="1" height="1" fill="#38bdf8"/>
      <rect x="3" y="3" width="1" height="1" fill="#38bdf8"/>
      <rect x="3" y="2" width="1" height="1" fill="#38bdf8"/>
      <rect x="2" y="3" width="1" height="1" fill="#38bdf8"/>
      <rect x="7" y="7" width="2" height="2" fill="#facc15"/>
      <rect x="12" y="12" width="2" height="2" fill="#ef4444"/>
    </svg>`,
  connect_4: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="1" y="2" width="14" height="12" fill="#2563eb"/>
      <rect x="3" y="4" width="2" height="2" fill="#1e293b"/>
      <rect x="7" y="4" width="2" height="2" fill="#facc15"/>
      <rect x="11" y="4" width="2" height="2" fill="#1e293b"/>
      <rect x="3" y="8" width="2" height="2" fill="#ef4444"/>
      <rect x="7" y="8" width="2" height="2" fill="#ef4444"/>
      <rect x="11" y="8" width="2" height="2" fill="#facc15"/>
      <rect x="3" y="11" width="2" height="2" fill="#facc15"/>
      <rect x="7" y="11" width="2" height="2" fill="#ef4444"/>
      <rect x="11" y="11" width="2" height="2" fill="#ef4444"/>
    </svg>`,
  air_hockey: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="2" y="1" width="12" height="14" fill="#e0f2fe"/>
      <rect x="2" y="7" width="12" height="2" fill="#93c5fd"/>
      <rect x="6" y="2" width="4" height="2" fill="#ef4444"/>
      <rect x="7" y="7" width="2" height="2" fill="#1e293b"/>
      <rect x="6" y="12" width="4" height="2" fill="#2563eb"/>
    </svg>`,
  sudoku: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="1" y="1" width="14" height="14" fill="#f5f5f4"/>
      <rect x="5" y="1" width="1" height="14" fill="#57534e"/>
      <rect x="10" y="1" width="1" height="14" fill="#57534e"/>
      <rect x="1" y="5" width="14" height="1" fill="#57534e"/>
      <rect x="1" y="10" width="14" height="1" fill="#57534e"/>
      <rect x="2" y="2" width="2" height="2" fill="#2563eb"/>
      <rect x="7" y="7" width="2" height="2" fill="#16a34a"/>
      <rect x="12" y="12" width="2" height="2" fill="#dc2626"/>
    </svg>`,
  snake_apple: `
    <svg class="slot-icon" viewBox="0 0 16 16" shape-rendering="crispEdges">
      <rect x="2" y="10" width="6" height="2" fill="#22c55e"/>
      <rect x="6" y="6" width="2" height="4" fill="#22c55e"/>
      <rect x="6" y="4" width="4" height="2" fill="#4ade80"/>
      <rect x="9" y="4" width="1" height="1" fill="#141414"/>
      <rect x="11" y="9" width="3" height="3" fill="#ef4444"/>
      <rect x="12" y="8" width="1" height="1" fill="#84cc16"/>
    </svg>`,
};

const WORKER_AVATARS = [
  // Designer: Cyan shirt + cap + blueprint
  `<svg width="28" height="28" viewBox="0 0 16 16" shape-rendering="crispEdges">
    <rect x="4" y="1" width="8" height="2" fill="#0284c7"/>
    <rect x="4" y="3" width="8" height="5" fill="#fed7aa"/>
    <rect x="5" y="5" width="2" height="1" fill="#1c1917"/>
    <rect x="9" y="5" width="2" height="1" fill="#1c1917"/>
    <rect x="3" y="8" width="10" height="5" fill="#38bdf8"/>
    <rect x="4" y="13" width="3" height="2" fill="#334155"/>
    <rect x="9" y="13" width="3" height="2" fill="#334155"/>
  </svg>`,
  // Developer: Orange helmet + visor + jacket
  `<svg width="28" height="28" viewBox="0 0 16 16" shape-rendering="crispEdges">
    <rect x="4" y="1" width="8" height="3" fill="#f97316"/>
    <rect x="4" y="4" width="8" height="4" fill="#fdba74"/>
    <rect x="5" y="5" width="6" height="1" fill="#0f172a"/>
    <rect x="3" y="8" width="10" height="5" fill="#65a30d"/>
    <rect x="4" y="13" width="3" height="2" fill="#1e293b"/>
    <rect x="9" y="13" width="3" height="2" fill="#1e293b"/>
  </svg>`,
  // QA Tester: Purple hood + gold badge
  `<svg width="28" height="28" viewBox="0 0 16 16" shape-rendering="crispEdges">
    <rect x="4" y="1" width="8" height="2" fill="#7c3aed"/>
    <rect x="4" y="3" width="8" height="5" fill="#fde68a"/>
    <rect x="5" y="5" width="2" height="1" fill="#1c1917"/>
    <rect x="9" y="5" width="2" height="1" fill="#1c1917"/>
    <rect x="3" y="8" width="10" height="5" fill="#a855f7"/>
    <rect x="7" y="9" width="2" height="2" fill="#facc15"/>
    <rect x="4" y="13" width="3" height="2" fill="#312e81"/>
    <rect x="9" y="13" width="3" height="2" fill="#312e81"/>
  </svg>`,
];

/* ==========================================================================
   SOFT 8-BIT WEB AUDIO SOUNDS (MUTE TOGGLEABLE)
   ========================================================================== */

function playTone(freq, duration = 0.06, type = "square", gainVal = 0.04) {
  if (state.muted) return;
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    if (!state.audioCtx) state.audioCtx = new AudioCtx();
    if (state.audioCtx.state === "suspended") state.audioCtx.resume();

    const osc = state.audioCtx.createOscillator();
    const gain = state.audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, state.audioCtx.currentTime);
    gain.gain.setValueAtTime(gainVal, state.audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, state.audioCtx.currentTime + duration);
    osc.connect(gain);
    gain.connect(state.audioCtx.destination);
    osc.start();
    osc.stop(state.audioCtx.currentTime + duration);
  } catch {
    // Ignore audio errors on restricted autoplay environments
  }
}

function playClickSound() {
  playTone(520, 0.045, "square", 0.03);
}

function playCraftStartSound() {
  playTone(392, 0.07, "square", 0.035);
  setTimeout(() => playTone(523, 0.08, "square", 0.035), 75);
}

function playAchievementSound() {
  playTone(523, 0.08, "triangle", 0.05);
  setTimeout(() => playTone(659, 0.08, "triangle", 0.05), 90);
  setTimeout(() => playTone(784, 0.16, "triangle", 0.05), 180);
}

function playErrorSound() {
  playTone(220, 0.14, "sawtooth", 0.035);
}

function playMobHitSound(isFriendly = false) {
  if (isFriendly) {
    playTone(680, 0.05, "triangle", 0.04);
    setTimeout(() => playTone(820, 0.06, "triangle", 0.035), 55);
  } else {
    playTone(280, 0.04, "sawtooth", 0.045);
    setTimeout(() => playTone(160, 0.08, "square", 0.04), 40);
  }
}

function playBirdFallSound() {
  playTone(760, 0.06, "square", 0.035);
  setTimeout(() => playTone(520, 0.07, "square", 0.035), 70);
  setTimeout(() => playTone(320, 0.09, "square", 0.035), 140);
  setTimeout(() => playTone(140, 0.08, "sawtooth", 0.04), 520);
}

/* ==========================================================================
   HELPERS & UI RENDERING
   ========================================================================== */

function getSelectedModel() {
  if (els.modelSelect.value === "custom") {
    return els.customModelInput.value.trim();
  }
  return els.modelSelect.value;
}

function formatCount(n) {
  return Number(n || 0).toLocaleString();
}

function formatRelativeTime(item) {
  if (item.time_label) return item.time_label;
  if (!item.created_at) return "Recently";
  const mins = Math.max(0, Math.floor((Date.now() / 1000 - item.created_at) / 60));
  if (mins < 1) return "Just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return days === 1 ? "1 day ago" : `${days} days ago`;
}

function renderCommunityCrafts(crafts) {
  if (!els.communityList) return;
  if (!crafts || crafts.length === 0) {
    els.communityList.innerHTML = `<p class="community-empty">No custom crafts yet — type a new idea and be the first!</p>`;
    return;
  }

  els.communityList.innerHTML = "";
  crafts.forEach((item) => {
    const card = document.createElement("div");
    card.className = "community-card";

    const title = document.createElement("div");
    title.className = "community-title";
    title.textContent = item.title || "Custom Game";

    const timeEl = document.createElement("div");
    timeEl.className = "community-time";
    timeEl.textContent = formatRelativeTime(item);

    const actions = document.createElement("div");
    actions.className = "community-actions";

    const loadBtn = document.createElement("button");
    loadBtn.type = "button";
    loadBtn.className = "stone-btn stone-btn-sm";
    loadBtn.textContent = "Load";
    loadBtn.addEventListener("click", () => {
      playClickSound();
      state.selectedPresetId = null;
      els.userInput.value = item.prompt || "";
      updateCraftButtonState();
      renderHotbar();
      els.buildView.classList.add("hidden");
      els.craftingView.classList.remove("hidden");
      els.userInput.focus();
    });
    actions.appendChild(loadBtn);

    if (item.play_url) {
      const playBtn = document.createElement("button");
      playBtn.type = "button";
      playBtn.className = "craft-btn craft-btn-sm";
      playBtn.textContent = "Play";
      playBtn.addEventListener("click", () => {
        playClickSound();
        const fullUrl = new URL(item.play_url, window.location.origin).href;
        els.liveLinkAnchor.href = fullUrl;
        els.liveLinkAnchor.textContent = fullUrl;
        els.openGameBtn.href = fullUrl;
        els.gameIframe.src = item.play_url;
        els.playModal.classList.remove("hidden");
      });
      actions.appendChild(playBtn);
    }

    card.appendChild(title);
    card.appendChild(timeEl);
    card.appendChild(actions);
    els.communityList.appendChild(card);
  });
}

async function refreshStats(recordVisit = false) {
  try {
    if (recordVisit && !sessionStorage.getItem("playforge_visited")) {
      await fetch("/api/visit", { method: "POST" });
      sessionStorage.setItem("playforge_visited", "1");
    }
    const res = await fetch("/api/stats");
    if (!res.ok) return;
    const stats = await res.json();
    if (els.statVisits) els.statVisits.textContent = formatCount(stats.visits);
    if (els.statRequests) els.statRequests.textContent = formatCount(stats.requests);
    renderCommunityCrafts(stats.community_crafts || []);
  } catch {
    // Non-critical telemetry
  }
}

function updateMuteUI() {
  const label = state.muted ? "Sound: OFF" : "Sound: ON";
  els.muteBtn.textContent = label;
  els.muteBtn.setAttribute("aria-pressed", String(state.muted));
  if (els.mobileMuteBtn) els.mobileMuteBtn.textContent = label;
}

function updateWorldTimeUI() {
  const isNight = state.worldTime === "night";
  const label = isNight ? "Time: Night" : "Time: Day";
  document.body.setAttribute("data-world", state.worldTime);
  els.worldTimeBtn.textContent = label;
  els.worldTimeBtn.setAttribute("aria-pressed", String(isNight));
  if (els.mobileTimeBtn) els.mobileTimeBtn.textContent = label;
}

function updateCraftButtonState() {
  const hasText = els.userInput.value.trim().length > 0;
  const isRunning = state.activeJob && ["running", "building"].includes(state.activeJob.status);
  const disabled = !hasText || isRunning;
  els.runBtn.disabled = disabled;
  els.runBtn.classList.toggle("is-disabled", disabled);
}

function showCraftingError(msg) {
  if (!msg) {
    els.errorBanner.classList.add("hidden");
    els.errorBanner.textContent = "";
    return;
  }
  els.errorBanner.textContent = msg;
  els.errorBanner.classList.remove("hidden");
}

function initWorkersAndXP() {
  WORKER_AVATARS.forEach((svg, idx) => {
    const el = document.getElementById(`worker-${idx}`);
    if (el) el.innerHTML = svg;
  });
  els.xpBar.innerHTML = Array.from({ length: 20 }, () => `<div class="xp-seg"></div>`).join("");
}

function setXP(percent, label) {
  const clamped = Math.max(0, Math.min(100, percent));
  const filledCount = Math.round((clamped / 100) * 20);
  const segs = els.xpBar.querySelectorAll(".xp-seg");
  segs.forEach((seg, i) => seg.classList.toggle("filled", i < filledCount));
  els.xpBar.setAttribute("aria-valuenow", String(clamped));
  els.xpPercentText.textContent = `${clamped}%`;
  els.xpStageText.textContent = label;
}

function showTooltip(preset) {
  els.tooltipTitle.textContent = preset.title;
  els.tooltipMode.textContent = preset.mode.toUpperCase();
  els.tooltipDesc.textContent = preset.summary;
  els.tooltip.classList.remove("hidden");
}

function hideTooltip() {
  els.tooltip.classList.add("hidden");
}

function renderHotbar() {
  const presets = state.crew?.presets || [];
  els.presetsGrid.innerHTML = "";
  presets.forEach((preset, idx) => {
    const slot = document.createElement("button");
    slot.type = "button";
    slot.className = `hotbar-slot ${state.selectedPresetId === preset.id ? "selected" : ""}`;
    slot.setAttribute("role", "option");
    slot.setAttribute("aria-selected", String(state.selectedPresetId === preset.id));
    slot.setAttribute("aria-label", `${preset.title} (${preset.mode})`);

    const isAI = preset.mode.toLowerCase().includes("ai");
    const iconSvg = PIXEL_ICONS[preset.id] || PIXEL_ICONS.brick_breaker;
    slot.innerHTML = `
      <span class="slot-num">${idx + 1}</span>
      ${iconSvg}
      <span class="slot-mode-dot ${isAI ? "ai" : ""}">${isAI ? "AI" : "1P"}</span>
    `;

    slot.addEventListener("mouseenter", () => showTooltip(preset));
    slot.addEventListener("mouseleave", hideTooltip);
    slot.addEventListener("focus", () => showTooltip(preset));
    slot.addEventListener("blur", hideTooltip);
    slot.addEventListener("click", () => selectPreset(preset));

    els.presetsGrid.appendChild(slot);
  });
}

function selectPreset(preset) {
  playClickSound();
  state.selectedPresetId = preset.id;
  els.userInput.value = preset.prompt;
  showCraftingError("");
  updateCraftButtonState();
  renderHotbar();

  // If user is on build view, switch back to Crafting Table so they see the loaded prompt
  els.buildView.classList.add("hidden");
  els.craftingView.classList.remove("hidden");
  els.userInput.focus();
}

function renderMarkdown(text) {
  if (window.marked && typeof window.marked.parse === "function") {
    return window.marked.parse(text || "");
  }
  const pre = document.createElement("pre");
  pre.textContent = text || "";
  return pre.outerHTML;
}

function getActiveOutputText() {
  const job = state.activeJob;
  if (!job) return "";
  if (state.activeTab === "final") return job.game_code || job.final_output || "";
  const idx = Number(state.activeTab.replace("stage-", ""));
  return job.stages[idx]?.output || "";
}

function renderBuildProgress() {
  const job = state.activeJob;
  if (!job) return;

  const doneCount = job.stages.length;
  const status = job.status;

  // Update 3 worker stations
  const stations = document.querySelectorAll(".worker-station");
  const stationTexts = [
    ["Sketching game loop...", "Blueprint ready!"],
    ["Writing Pygame code...", "Code compiled!"],
    ["Checking physics & bugs...", "QA verified!"],
  ];

  stations.forEach((station, idx) => {
    station.classList.remove("active", "done");
    const statusEl = document.getElementById(`worker-status-${idx}`);
    if (idx < doneCount) {
      station.classList.add("done");
      statusEl.textContent = stationTexts[idx][1];
    } else if (status === "running" && idx === doneCount) {
      station.classList.add("active");
      statusEl.textContent = stationTexts[idx][0];
    } else {
      statusEl.textContent = "Waiting...";
    }
  });

  // Check if QA mentioned fixes/improvements
  if (doneCount >= 3 && job.stages[2]?.output) {
    const qaLower = job.stages[2].output.toLowerCase();
    if (qaLower.includes("fix") || qaLower.includes("improv")) {
      document.getElementById("worker-status-2").textContent = "QA applied fixes!";
    }
  }

  // XP Bar & Status Badge
  els.runStatusBadge.className = "stone-badge";
  if (status === "running") {
    const pct = [15, 42, 70][doneCount] || 75;
    const labels = [
      "Designer is planning mechanics...",
      "Developer is writing Pygame script...",
      "QA Tester is reviewing & fixing...",
    ];
    setXP(pct, labels[doneCount] || "Working...");
    els.runStatusBadge.classList.add("warn");
    els.runStatusBadge.textContent = `Stage ${doneCount + 1}/3`;
  } else if (status === "building") {
    setXP(88, "Compiling WebAssembly package...");
    els.runStatusBadge.classList.add("warn");
    els.runStatusBadge.textContent = "Packing WASM";
  } else if (status === "completed" && job.build_status === "ready") {
    const xpMsg = job.cached
      ? "Instant Cached Build! (0 LLM calls used)"
      : "Complete! Live WebAssembly game ready.";
    setXP(100, xpMsg);
    els.runStatusBadge.classList.add("ok");
    els.runStatusBadge.textContent = job.cached ? "Instant" : "Crafted";
  } else {
    els.runStatusBadge.classList.add("err");
    els.runStatusBadge.textContent = "Failed";
  }

  if (els.recraftBtn) {
    els.recraftBtn.classList.toggle("hidden", !(job.cached && status === "completed"));
  }

  // Error box
  const rawFailMsg =
    status === "failed"
      ? job.error || "Crew execution failed."
      : status === "completed" && job.build_status === "failed"
      ? `Pygbag build failed: ${job.build_error || "Unknown error"}`
      : null;

  let failMsg = rawFailMsg;
  if (rawFailMsg) {
    const lower = rawFailMsg.toLowerCase();
    if (lower.includes("resource_exhausted") || lower.includes("resource exhausted") || lower.includes("429") || lower.includes("quota")) {
      failMsg = "Free daily Gemini quota reached! Open Settings (top-right) and paste your own free Gemini API key to keep crafting.";
      els.settingsPanel.classList.remove("hidden");
      els.settingsToggleBtn.setAttribute("aria-expanded", "true");
    }
  }

  if (failMsg) {
    els.buildErrorMsg.textContent = failMsg;
    els.buildErrorBox.classList.remove("hidden");
  } else {
    els.buildErrorBox.classList.add("hidden");
  }

  // Logs & Stage Tabs
  els.outputTabs.innerHTML = "";
  const tabs = [];
  if (job.final_output) tabs.push({ id: "final", label: "Final Code" });
  job.stages.forEach((s, i) => tabs.push({ id: `stage-${i}`, label: s.task_name }));

  if (tabs.length === 0) {
    els.outputBody.innerHTML = `<p>Agents are starting up...</p>`;
    return;
  }

  if (!tabs.some((t) => t.id === state.activeTab)) {
    state.activeTab = tabs[tabs.length - 1].id;
  }

  tabs.forEach((t) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `tab-btn ${state.activeTab === t.id ? "active" : ""}`;
    btn.textContent = t.label;
    btn.addEventListener("click", () => {
      playClickSound();
      state.activeTab = t.id;
      renderBuildProgress();
    });
    els.outputTabs.appendChild(btn);
  });

  els.outputBody.innerHTML = renderMarkdown(getActiveOutputText());
}

function openPlayModal() {
  const job = state.activeJob;
  if (!job?.play_url) return;
  const fullUrl = new URL(job.play_url, window.location.origin).href;
  els.liveLinkAnchor.href = fullUrl;
  els.liveLinkAnchor.textContent = fullUrl;
  els.openGameBtn.href = fullUrl;
  els.gameIframe.src = job.play_url;
  els.playModal.classList.remove("hidden");
}

function closePlayModal() {
  els.playModal.classList.add("hidden");
  els.gameIframe.src = "about:blank";
}

function closeEventSource() {
  if (state.eventSource) {
    state.eventSource.close();
    state.eventSource = null;
  }
}

function startStreamingJob(jobId) {
  const es = new EventSource(`/api/jobs/${jobId}/stream`);
  state.eventSource = es;

  es.onmessage = (event) => {
    const snapshot = JSON.parse(event.data);
    const prevStages = state.activeJob?.stages?.length || 0;
    state.activeJob = snapshot;

    if (snapshot.stages.length > prevStages) {
      playClickSound();
      state.activeTab = `stage-${snapshot.stages.length - 1}`;
    }
    if (snapshot.status === "completed") {
      state.activeTab = "final";
    }

    renderBuildProgress();

    if (snapshot.status === "completed" || snapshot.status === "failed") {
      updateCraftButtonState();
      closeEventSource();
      if (snapshot.status === "completed" && snapshot.play_url) {
        playAchievementSound();
        els.achievementToast.classList.remove("hidden");
        refreshStats(false);
      } else {
        playErrorSound();
      }
    }
  };

  es.onerror = () => {
    updateCraftButtonState();
    closeEventSource();
  };
}

async function runGameCrew(overridePrompt = null, forceRecraft = false) {
  if (!state.crew) return;
  const userInput = (overridePrompt ?? els.userInput.value).trim();
  if (!userInput) {
    showCraftingError("Write a game idea or click a cartridge in the hotbar first.");
    playErrorSound();
    return;
  }

  state.lastInput = userInput;
  showCraftingError("");
  els.achievementToast.classList.add("hidden");
  closeEventSource();
  playCraftStartSound();

  els.craftingView.classList.add("hidden");
  els.buildView.classList.remove("hidden");

  try {
    const res = await fetch("/api/jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        crew_id: state.crew.id,
        user_input: userInput,
        model: getSelectedModel() || null,
        api_key: els.apiKeyInput.value.trim() || null,
        force_recraft: forceRecraft,
      }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to start crafting.");

    if (data.status === "completed" && data.cached) {
      const jobRes = await fetch(`/api/jobs/${data.job_id}`);
      state.activeJob = await jobRes.json();
      state.activeTab = "final";
      updateCraftButtonState();
      renderBuildProgress();
      playAchievementSound();
      els.achievementToast.classList.remove("hidden");
      refreshStats(false);
      return;
    }

    state.activeJob = {
      job_id: data.job_id,
      crew_id: state.crew.id,
      status: "running",
      stages: [],
      final_output: null,
      play_url: null,
    };
    state.activeTab = "stage-0";
    updateCraftButtonState();
    renderBuildProgress();
    startStreamingJob(data.job_id);
  } catch (err) {
    state.activeJob = { status: "failed", stages: [], error: err.message };
    updateCraftButtonState();
    renderBuildProgress();
    playErrorSound();
  }
}

async function resumeFailedJob() {
  const jobId = state.activeJob?.job_id;
  if (!jobId) {
    if (state.lastInput) runGameCrew(state.lastInput, true);
    return;
  }

  els.achievementToast.classList.add("hidden");
  closeEventSource();
  playCraftStartSound();

  try {
    const res = await fetch(`/api/jobs/${jobId}/resume`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: getSelectedModel() || null,
        api_key: els.apiKeyInput.value.trim() || null,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Failed to resume job.");

    state.activeJob.status = "running";
    state.activeJob.error = null;
    updateCraftButtonState();
    renderBuildProgress();
    startStreamingJob(jobId);
  } catch (err) {
    state.activeJob.status = "failed";
    state.activeJob.error = err.message;
    updateCraftButtonState();
    renderBuildProgress();
    playErrorSound();
  }
}

async function init() {
  initWorkersAndXP();
  updateMuteUI();
  updateWorldTimeUI();
  updateCraftButtonState();

  try {
    const [healthRes, crewsRes] = await Promise.all([
      fetch("/api/health"),
      fetch("/api/crews"),
    ]);
    const health = await healthRes.json();
    const crewsData = await crewsRes.json();

    if (!health.has_server_api_key) {
      els.settingsPanel.classList.remove("hidden");
    }

    state.crew = (crewsData.crews || [])[0] || null;
    renderHotbar();
    refreshStats(true);
  } catch (err) {
    showCraftingError("Failed to connect to backend: " + err.message);
  }
}

/* ==========================================================================
   EVENT LISTENERS
   ========================================================================== */

function toggleWorldTime() {
  playClickSound();
  state.worldTime = state.worldTime === "night" ? "day" : "night";
  localStorage.setItem("craft_world_time", state.worldTime);
  updateWorldTimeUI();
}

function toggleMute() {
  state.muted = !state.muted;
  localStorage.setItem("craft_muted", String(state.muted));
  updateMuteUI();
  if (!state.muted) playClickSound();
}

function toggleSettingsPanel() {
  playClickSound();
  const isHidden = els.settingsPanel.classList.toggle("hidden");
  els.settingsToggleBtn.setAttribute("aria-expanded", String(!isHidden));
  if (els.mobileMenuBtn) {
    els.mobileMenuBtn.setAttribute("aria-expanded", String(!isHidden));
  }
}

els.worldTimeBtn.addEventListener("click", toggleWorldTime);
els.muteBtn.addEventListener("click", toggleMute);
els.settingsToggleBtn.addEventListener("click", toggleSettingsPanel);
if (els.mobileTimeBtn) els.mobileTimeBtn.addEventListener("click", toggleWorldTime);
if (els.mobileMuteBtn) els.mobileMuteBtn.addEventListener("click", toggleMute);
if (els.mobileMenuBtn) els.mobileMenuBtn.addEventListener("click", toggleSettingsPanel);

els.modelSelect.addEventListener("change", () => {
  els.customModelInput.classList.toggle("hidden", els.modelSelect.value !== "custom");
});

els.userInput.addEventListener("input", updateCraftButtonState);

els.userInput.addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
    e.preventDefault();
    runGameCrew();
  }
});

// Number keys 1-7 select hotbar slots when not typing in inputs
document.addEventListener("keydown", (e) => {
  const tag = document.activeElement?.tagName;
  if (tag === "TEXTAREA" || tag === "INPUT" || tag === "SELECT") return;
  if (e.key >= "1" && e.key <= "7") {
    const idx = Number(e.key) - 1;
    const preset = state.crew?.presets?.[idx];
    if (preset) selectPreset(preset);
  } else if (e.key === "Escape" && !els.playModal.classList.contains("hidden")) {
    closePlayModal();
  }
});

els.clearBtn.addEventListener("click", () => {
  playClickSound();
  state.selectedPresetId = null;
  els.userInput.value = "";
  showCraftingError("");
  updateCraftButtonState();
  renderHotbar();
  els.userInput.focus();
});

els.runBtn.addEventListener("click", () => runGameCrew());

els.backToCraftBtn.addEventListener("click", () => {
  playClickSound();
  els.buildView.classList.add("hidden");
  els.craftingView.classList.remove("hidden");
});

els.retryBtn.addEventListener("click", resumeFailedJob);

if (els.recraftBtn) {
  els.recraftBtn.addEventListener("click", () => {
    if (state.lastInput) runGameCrew(state.lastInput, true);
  });
}

els.achievementPlayBtn.addEventListener("click", () => {
  playClickSound();
  openPlayModal();
});

els.closeModalBtn.addEventListener("click", () => {
  playClickSound();
  closePlayModal();
});

els.copyLinkBtn.addEventListener("click", async () => {
  const url = els.liveLinkAnchor.href;
  if (!url || url === "#") return;
  await navigator.clipboard.writeText(url);
  playClickSound();
  els.copyLinkBtn.textContent = "Copied!";
  setTimeout(() => {
    els.copyLinkBtn.textContent = "Copy Link";
  }, 1500);
});

els.copyBtn.addEventListener("click", async () => {
  const text = getActiveOutputText();
  if (!text) return;
  await navigator.clipboard.writeText(text);
  playClickSound();
  els.copyBtn.textContent = "Copied!";
  setTimeout(() => {
    els.copyBtn.textContent = "Copy";
  }, 1500);
});

els.downloadBtn.addEventListener("click", () => {
  const text = state.activeJob?.game_code || getActiveOutputText();
  if (!text) return;
  playClickSound();
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "main.py";
  a.click();
  URL.revokeObjectURL(url);
});

init();

document.querySelectorAll(".ground-mob").forEach((mob) => {
  mob.addEventListener("click", () => {
    const isFriendly = mob.classList.contains("mob-sheep") || mob.classList.contains("mob-chicken");
    playMobHitSound(isFriendly);
    mob.classList.remove("mob-hit");
    void mob.offsetWidth;
    mob.classList.add("mob-hit");
    setTimeout(() => mob.classList.remove("mob-hit"), 240);
  });
});

document.querySelectorAll(".pixel-bird").forEach((bird) => {
  bird.addEventListener("click", () => {
    if (bird.classList.contains("bird-falling")) return;
    playBirdFallSound();

    const rect = bird.getBoundingClientRect();
    bird.style.left = `${rect.left}px`;
    bird.style.top = `${rect.top}px`;
    bird.classList.add("bird-falling");

    requestAnimationFrame(() => {
      bird.style.top = `${window.innerHeight - 94}px`;
    });

    // Respawn back into the sky after resting briefly on the grass
    setTimeout(() => {
      bird.classList.remove("bird-falling");
      bird.style.left = "";
      bird.style.top = "";
    }, 2200);
  });
});
