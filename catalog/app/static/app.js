const state = {
  entries: [],
  filtered: [],
  selected: null,
  simulator: "all",
  status: "all",
  query: "",
  tab: "overview",
  analysis: null,
  classNames: [],
  analysisHealth: null,
  selectedComponent: -1,
  drawMode: false,
  addDrag: null,
  suppressNextAnalysisClick: false,
};

const els = {
  totalCount: document.getElementById("totalCount"),
  entryList: document.getElementById("entryList"),
  statsGrid: document.getElementById("statsGrid"),
  searchInput: document.getElementById("searchInput"),
  statusFilter: document.getElementById("statusFilter"),
  refreshButton: document.getElementById("refreshButton"),
  selectedSimulator: document.getElementById("selectedSimulator"),
  selectedTitle: document.getElementById("selectedTitle"),
  selectedMeta: document.getElementById("selectedMeta"),
  schematicImage: document.getElementById("schematicImage"),
  emptySchematic: document.getElementById("emptySchematic"),
  sourcePath: document.getElementById("sourcePath"),
  mainFile: document.getElementById("mainFile"),
  fileCounts: document.getElementById("fileCounts"),
  manifestPath: document.getElementById("manifestPath"),
  tagRow: document.getElementById("tagRow"),
  descriptionView: document.getElementById("descriptionView"),
  fileList: document.getElementById("fileList"),
  filePreview: document.getElementById("filePreview"),
  editForm: document.getElementById("editForm"),
  titleField: document.getElementById("titleField"),
  statusField: document.getElementById("statusField"),
  topologyField: document.getElementById("topologyField"),
  applicationField: document.getElementById("applicationField"),
  keywordsField: document.getElementById("keywordsField"),
  notesField: document.getElementById("notesField"),
  saveMessage: document.getElementById("saveMessage"),
  openFolderLink: document.getElementById("openFolderLink"),
  analysisHealth: document.getElementById("analysisHealth"),
  analyzeButton: document.getElementById("analyzeButton"),
  loadAnalysisButton: document.getElementById("loadAnalysisButton"),
  drawBoxButton: document.getElementById("drawBoxButton"),
  removeBoxButton: document.getElementById("removeBoxButton"),
  rebuildConnectivityButton: document.getElementById("rebuildConnectivityButton"),
  regenerateNetlistButton: document.getElementById("regenerateNetlistButton"),
  saveAnalysisButton: document.getElementById("saveAnalysisButton"),
  analysisMessage: document.getElementById("analysisMessage"),
  analysisImage: document.getElementById("analysisImage"),
  analysisOverlay: document.getElementById("analysisOverlay"),
  analysisCount: document.getElementById("analysisCount"),
  componentList: document.getElementById("componentList"),
  analysisNetlist: document.getElementById("analysisNetlist"),
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function splitTags(value) {
  return String(value || "")
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function formatTags(values) {
  return (values || []).join(", ");
}

function formatBytes(value) {
  if (value === null || value === undefined) return "";
  if (value < 1024) return `${value} B`;
  if (value < 1024 * 1024) return `${(value / 1024).toFixed(1)} KB`;
  return `${(value / 1024 / 1024).toFixed(1)} MB`;
}

function statusClass(status) {
  return `status-${String(status || "").replaceAll("_", "_")}`;
}

function entrySearchText(entry) {
  const classification = entry.classification || {};
  return [
    entry.id,
    entry.title,
    entry.simulator,
    entry.status,
    entry.main_file,
    entry.source?.path,
    ...(classification.topology || []),
    ...(classification.application || []),
    ...(classification.keywords || []),
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
}

function applyFilters() {
  const query = state.query.trim().toLowerCase();
  state.filtered = state.entries.filter((entry) => {
    const simulatorOk = state.simulator === "all" || entry.simulator === state.simulator;
    const statusOk = state.status === "all" || entry.status === state.status;
    const queryOk = !query || entrySearchText(entry).includes(query);
    return simulatorOk && statusOk && queryOk;
  });
  renderEntryList();
}

function renderStats(payload) {
  const stats = payload.stats || {};
  const order = ["ltspice", "ngspice", "plecs", "simplis"];
  els.totalCount.textContent = payload.count || 0;
  els.statsGrid.innerHTML = order
    .map((name) => {
      return `<div class="stat-item"><strong>${stats[name] || 0}</strong><span>${escapeHtml(name)}</span></div>`;
    })
    .join("");
}

function renderEntryList() {
  if (!state.filtered.length) {
    els.entryList.innerHTML = '<div class="empty-state">No entries match the current filters.</div>';
    return;
  }
  els.entryList.innerHTML = state.filtered
    .map((entry) => {
      const active = state.selected?.id === entry.id ? " active" : "";
      const schematic = entry.schematic_url
        ? `<img src="${entry.schematic_url}" alt="">`
        : '<div class="empty-state">No image</div>';
      return `
        <button class="entry-row${active}" data-entry-id="${entry.id}" type="button">
          ${schematic}
          <span>
            <span class="entry-title">${escapeHtml(entry.title)}</span>
            <span class="entry-meta">
              <span class="sim-pill">${escapeHtml(entry.simulator)}</span>
              <span class="status-pill ${statusClass(entry.status)}">${escapeHtml(entry.status)}</span>
            </span>
          </span>
        </button>
      `;
    })
    .join("");

  for (const button of els.entryList.querySelectorAll("[data-entry-id]")) {
    button.addEventListener("click", () => selectEntry(button.dataset.entryId));
  }
}

function renderMarkdown(markdown) {
  const lines = String(markdown || "").split(/\r?\n/);
  const html = [];
  let inList = false;
  let inCode = false;
  let codeLines = [];

  function closeList() {
    if (inList) {
      html.push("</ul>");
      inList = false;
    }
  }

  for (const line of lines) {
    if (line.trim().startsWith("```")) {
      if (inCode) {
        html.push(`<pre><code>${escapeHtml(codeLines.join("\n"))}</code></pre>`);
        codeLines = [];
      } else {
        closeList();
      }
      inCode = !inCode;
      continue;
    }
    if (inCode) {
      codeLines.push(line);
      continue;
    }
    if (line.startsWith("# ")) {
      closeList();
      html.push(`<h1>${escapeHtml(line.slice(2))}</h1>`);
    } else if (line.startsWith("## ")) {
      closeList();
      html.push(`<h2>${escapeHtml(line.slice(3))}</h2>`);
    } else if (line.startsWith("### ")) {
      closeList();
      html.push(`<h3>${escapeHtml(line.slice(4))}</h3>`);
    } else if (line.startsWith("- ")) {
      if (!inList) {
        html.push("<ul>");
        inList = true;
      }
      html.push(`<li>${escapeHtml(line.slice(2))}</li>`);
    } else if (line.trim()) {
      closeList();
      html.push(`<p>${escapeHtml(line)}</p>`);
    } else {
      closeList();
    }
  }
  closeList();
  return html.join("");
}

function renderTags(classification) {
  const tags = [
    ...(classification?.topology || []).map((tag) => `topology: ${tag}`),
    ...(classification?.application || []).map((tag) => `application: ${tag}`),
    ...(classification?.keywords || []),
  ];
  els.tagRow.innerHTML = tags.length
    ? tags.map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("")
    : '<span class="empty-state">No classification tags yet.</span>';
}

function renderDetail(entry) {
  state.selected = entry;
  const manifest = entry.manifest_data || {};
  const files = manifest.files || {};
  const classification = manifest.classification || {};

  els.selectedSimulator.textContent = entry.simulator || "entry";
  els.selectedTitle.textContent = entry.title || entry.id;
  els.selectedMeta.textContent = `${entry.id} | ${entry.status}`;
  els.sourcePath.textContent = manifest.source?.path || "";
  els.mainFile.textContent = files.main_simulation_file || "";
  els.manifestPath.textContent = entry.manifest || "";
  els.fileCounts.textContent = `${entry.source_file_count} source, ${entry.result_file_count} result, ${entry.doc_file_count} doc`;
  els.descriptionView.innerHTML = renderMarkdown(entry.description);
  renderTags(classification);

  if (entry.schematic_url) {
    els.schematicImage.src = `${entry.schematic_url}?t=${Date.now()}`;
    els.schematicImage.hidden = false;
    els.emptySchematic.hidden = true;
  } else {
    els.schematicImage.hidden = true;
    els.emptySchematic.hidden = false;
  }

  els.openFolderLink.href = `/entry-file/${entry.id}/${files.main_simulation_file || "manifest.yaml"}`;
  els.openFolderLink.classList.remove("disabled");

  els.titleField.value = manifest.title || entry.title || "";
  els.statusField.value = manifest.status || entry.status || "needs_verification";
  els.topologyField.value = formatTags(classification.topology);
  els.applicationField.value = formatTags(classification.application);
  els.keywordsField.value = formatTags(classification.keywords);
  els.notesField.value = manifest.notes || "";
  els.saveMessage.textContent = "";

  renderFiles(entry.files || [], entry.id);
  resetAnalysisPanel(entry);
  loadSavedAnalysis(entry.id, true).catch(() => {});
  renderEntryList();
}

function setAnalysisMessage(message, isError = false) {
  els.analysisMessage.textContent = message || "";
  els.analysisMessage.classList.toggle("error", Boolean(isError));
}

function setAnalysisControlsEnabled(enabled) {
  els.analyzeButton.disabled = !enabled || !state.selected?.schematic_url;
  els.loadAnalysisButton.disabled = !state.selected;
  els.drawBoxButton.disabled = !enabled || !state.analysis;
  els.removeBoxButton.disabled = !enabled || !state.analysis || state.selectedComponent < 0;
  els.rebuildConnectivityButton.disabled = !enabled || !state.analysis;
  els.regenerateNetlistButton.disabled = !enabled || !state.analysis;
  els.saveAnalysisButton.disabled = !state.analysis;
}

function resetAnalysisPanel(entry) {
  state.analysis = null;
  state.selectedComponent = -1;
  state.drawMode = false;
  state.addDrag = null;
  state.suppressNextAnalysisClick = false;
  setAnalysisMessage("");
  els.drawBoxButton.classList.remove("active");
  els.analysisCount.textContent = "0";
  els.componentList.innerHTML = '<div class="empty-state">No recognition results loaded.</div>';
  els.analysisNetlist.value = "";
  if (entry.schematic_url) {
    els.analysisImage.src = `${entry.schematic_url}?t=${Date.now()}`;
    els.analysisImage.hidden = false;
  } else {
    els.analysisImage.removeAttribute("src");
    els.analysisImage.hidden = true;
  }
  drawAnalysisOverlay();
  setAnalysisControlsEnabled(Boolean(state.analysisHealth?.ok));
}

function classOptions(selected) {
  const names = state.classNames.length ? state.classNames : ["ac_src", "battery", "cap", "curr_src", "diode", "ground", "inductor", "misc", "resistor", "swi_ideal", "swi_real", "volt_src", "xformer"];
  return names
    .map((name) => `<option value="${escapeHtml(name)}"${name === selected ? " selected" : ""}>${escapeHtml(name)}</option>`)
    .join("");
}

function renderAnalysisList() {
  const detections = state.analysis?.detections || [];
  els.analysisCount.textContent = detections.length;
  if (!detections.length) {
    els.componentList.innerHTML = '<div class="empty-state">No components recognized.</div>';
    setAnalysisControlsEnabled(Boolean(state.analysisHealth?.ok));
    return;
  }
  els.componentList.innerHTML = detections
    .map((det, index) => {
      const confidence = `${Math.round((det.confidence || 0) * 100)}%`;
      const bbox = det.bbox_orig || {};
      const selected = state.selectedComponent === index ? " selected" : "";
      return `
        <div class="component-row${selected}" data-index="${index}">
          <span class="component-index">${index + 1}</span>
          <select class="component-type" data-index="${index}">${classOptions(det.type)}</select>
          <span class="component-confidence">${escapeHtml(confidence)}</span>
          <code>${escapeHtml(`${bbox.x ?? 0},${bbox.y ?? 0} ${bbox.w ?? 0}x${bbox.h ?? 0}`)}</code>
        </div>
      `;
    })
    .join("");

  for (const select of els.componentList.querySelectorAll(".component-type")) {
    select.addEventListener("change", () => {
      const index = Number(select.dataset.index);
      const value = select.value;
      if (state.analysis?.detections?.[index]) state.analysis.detections[index].type = value;
      if (state.analysis?.components?.[index]) state.analysis.components[index].type = value;
      drawAnalysisOverlay();
      setAnalysisMessage("Labels changed. Regenerate the netlist or save labels when ready.");
    });
  }
  for (const row of els.componentList.querySelectorAll(".component-row")) {
    row.addEventListener("click", (event) => {
      if (event.target.tagName === "SELECT") return;
      state.selectedComponent = Number(row.dataset.index);
      renderAnalysisList();
      drawAnalysisOverlay();
    });
  }
  setAnalysisControlsEnabled(Boolean(state.analysisHealth?.ok));
}

function drawAnalysisOverlay() {
  const canvas = els.analysisOverlay;
  const img = els.analysisImage;
  const ctx = canvas.getContext("2d");
  const displayWidth = img.hidden ? 0 : img.clientWidth;
  const displayHeight = img.hidden ? 0 : img.clientHeight;
  const dpr = window.devicePixelRatio || 1;
  canvas.style.width = `${displayWidth}px`;
  canvas.style.height = `${displayHeight}px`;
  canvas.width = Math.max(1, Math.round(displayWidth * dpr));
  canvas.height = Math.max(1, Math.round(displayHeight * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, displayWidth, displayHeight);

  const analysis = state.analysis;
  if (!analysis || !displayWidth || !displayHeight) return;
  const scaleX = displayWidth / (analysis.image_width || img.naturalWidth || displayWidth);
  const scaleY = displayHeight / (analysis.image_height || img.naturalHeight || displayHeight);
  ctx.font = "12px Arial";
  ctx.lineWidth = 2;
  for (const [index, det] of (analysis.detections || []).entries()) {
    const box = det.bbox_orig || {};
    const x = (box.x || 0) * scaleX;
    const y = (box.y || 0) * scaleY;
    const w = (box.w || 0) * scaleX;
    const h = (box.h || 0) * scaleY;
    const label = `${index + 1} ${det.type || ""}`;
    const hue = (index * 47) % 360;
    const selected = state.selectedComponent === index;
    ctx.strokeStyle = selected ? "#111827" : `hsl(${hue}, 72%, 38%)`;
    ctx.fillStyle = `hsla(${hue}, 72%, 38%, 0.16)`;
    ctx.fillRect(x, y, w, h);
    ctx.lineWidth = selected ? 3 : 2;
    ctx.strokeRect(x, y, w, h);
    const textWidth = ctx.measureText(label).width + 8;
    ctx.fillStyle = selected ? "#111827" : `hsl(${hue}, 72%, 30%)`;
    ctx.fillRect(x, Math.max(0, y - 18), textWidth, 18);
    ctx.fillStyle = "#fff";
    ctx.fillText(label, x + 4, Math.max(12, y - 5));
  }

  if (state.addDrag) {
    const { x0, y0, x1, y1 } = state.addDrag;
    const x = Math.min(x0, x1) * scaleX;
    const y = Math.min(y0, y1) * scaleY;
    const w = Math.abs(x1 - x0) * scaleX;
    const h = Math.abs(y1 - y0) * scaleY;
    ctx.save();
    ctx.strokeStyle = "#111827";
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    ctx.strokeRect(x, y, Math.max(1, w), Math.max(1, h));
    ctx.restore();
  }
}

function analysisPointFromEvent(event) {
  const rect = els.analysisOverlay.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;
  const width = state.analysis?.image_width || els.analysisImage.naturalWidth || rect.width || 1;
  const height = state.analysis?.image_height || els.analysisImage.naturalHeight || rect.height || 1;
  const ix = Math.max(0, Math.min(width, x * width / Math.max(1, rect.width)));
  const iy = Math.max(0, Math.min(height, y * height / Math.max(1, rect.height)));
  return { ix, iy };
}

function clampAnalysisBox(x, y, w, h) {
  const width = state.analysis?.image_width || els.analysisImage.naturalWidth || 1;
  const height = state.analysis?.image_height || els.analysisImage.naturalHeight || 1;
  x = Math.max(0, Math.min(Math.round(x), width - 1));
  y = Math.max(0, Math.min(Math.round(y), height - 1));
  w = Math.max(4, Math.min(Math.round(w), width - x));
  h = Math.max(4, Math.min(Math.round(h), height - y));
  return { x, y, w, h };
}

function pickAnalysisDetection(ix, iy) {
  const detections = state.analysis?.detections || [];
  for (let i = detections.length - 1; i >= 0; i -= 1) {
    const box = detections[i].bbox_orig || {};
    const x = box.x || 0;
    const y = box.y || 0;
    const w = box.w || 0;
    const h = box.h || 0;
    if (ix >= x && ix <= x + w && iy >= y && iy <= y + h) return i;
  }
  return -1;
}

function blobToDataUrl(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(reader.error || new Error("image read failed"));
    reader.readAsDataURL(blob);
  });
}

async function ensureAnalysisImageBase64() {
  if (state.analysis?.image_png_base64) return state.analysis.image_png_base64;
  if (!state.selected?.schematic_url) throw new Error("No schematic image available");
  const response = await fetch(state.selected.schematic_url);
  if (!response.ok) throw new Error("Could not load schematic image for editing");
  const dataUrl = await blobToDataUrl(await response.blob());
  const base64 = dataUrl.includes(",") ? dataUrl.split(",", 2)[1] : dataUrl;
  if (state.analysis) state.analysis.image_png_base64 = base64;
  return base64;
}

async function rebuildAnalysisConnectivity(message = "Connectivity updated.") {
  if (!state.analysis) return;
  setAnalysisMessage("Rebuilding wiring...");
  setAnalysisControlsEnabled(false);
  const imageBase64 = await ensureAnalysisImageBase64();
  const payload = await apiJson("/api/schematic-analysis/rebuild-connectivity", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      image_png_base64: imageBase64,
      image_name: state.analysis.image_name || "schematic.png",
      components: state.analysis.components || [],
    }),
  });
  state.analysis = {
    ...state.analysis,
    ...payload,
    image_png_base64: imageBase64,
    image_width: state.analysis.image_width,
    image_height: state.analysis.image_height,
    class_names: state.analysis.class_names || state.classNames,
  };
  if (state.selectedComponent >= state.analysis.components.length) {
    state.selectedComponent = state.analysis.components.length - 1;
  }
  els.analysisNetlist.value = state.analysis.netlist || "";
  renderAnalysisList();
  drawAnalysisOverlay();
  setAnalysisMessage(message, false);
}

async function finalizeAnalysisBox(x0, y0, x1, y1) {
  if (!state.analysis) return;
  const x = Math.min(x0, x1);
  const y = Math.min(y0, y1);
  const box = clampAnalysisBox(x, y, Math.abs(x1 - x0), Math.abs(y1 - y0));
  if (box.w < 4 || box.h < 4) {
    setAnalysisMessage("Box too small.", true);
    return;
  }
  const mapped = await apiJson("/api/schematic-analysis/bbox-orig-to-skel", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      x: box.x,
      y: box.y,
      w: box.w,
      h: box.h,
      image_width: state.analysis.image_width,
      image_height: state.analysis.image_height,
    }),
  });
  const defaultType = state.classNames.includes("misc") ? "misc" : state.classNames[0] || "misc";
  const newComponent = {
    type: defaultType,
    location: mapped.location_skel,
    orientation: box.h > box.w ? "v" : "h",
    confidence: 1.0,
  };
  state.analysis.components.push(newComponent);
  state.suppressNextAnalysisClick = true;
  try {
    await rebuildAnalysisConnectivity("Added component. Choose a class if needed.");
    state.selectedComponent = state.analysis.components.length - 1;
  } catch (error) {
    state.analysis.components.pop();
    throw error;
  } finally {
    state.drawMode = false;
    state.addDrag = null;
    els.drawBoxButton.classList.remove("active");
    renderAnalysisList();
    drawAnalysisOverlay();
  }
}

async function removeSelectedAnalysisBox() {
  if (!state.analysis || state.selectedComponent < 0) return;
  const removed = state.analysis.components.splice(state.selectedComponent, 1);
  const previousSelection = state.selectedComponent;
  state.selectedComponent = Math.min(state.selectedComponent, state.analysis.components.length - 1);
  state.suppressNextAnalysisClick = true;
  try {
    await rebuildAnalysisConnectivity("Removed component and rebuilt wiring.");
  } catch (error) {
    state.analysis.components.splice(previousSelection, 0, removed[0]);
    state.selectedComponent = previousSelection;
    renderAnalysisList();
    drawAnalysisOverlay();
    throw error;
  }
}

function toggleAnalysisDrawMode() {
  if (!state.analysis) return;
  state.drawMode = !state.drawMode;
  state.addDrag = null;
  els.drawBoxButton.classList.toggle("active", state.drawMode);
  setAnalysisMessage(
    state.drawMode ? "Drag on the schematic to add a component box. Press Esc to cancel." : "Draw mode off.",
    false,
  );
  drawAnalysisOverlay();
}

function applyAnalysisBundle(bundle) {
  state.analysis = {
    ...bundle,
    detections: bundle.detections || [],
    components: bundle.components || [],
    incidence_matrix: bundle.incidence_matrix || [],
    class_names: bundle.class_names || state.classNames,
  };
  state.selectedComponent = -1;
  state.drawMode = false;
  state.addDrag = null;
  els.drawBoxButton.classList.remove("active");
  if (state.analysis.class_names?.length) state.classNames = state.analysis.class_names;
  els.analysisNetlist.value = state.analysis.netlist || "";
  renderAnalysisList();
  drawAnalysisOverlay();
}

async function apiJson(url, options = {}) {
  const response = await fetch(url, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.error || `HTTP ${response.status}`);
  return payload;
}

async function loadAnalysisRuntime() {
  const [health, classes] = await Promise.all([
    apiJson("/api/schematic-analysis/health"),
    apiJson("/api/schematic-analysis/classes"),
  ]);
  state.analysisHealth = health;
  state.classNames = classes.class_names || [];
  const missing = Object.entries(health.dependencies || {})
    .filter(([, ok]) => !ok)
    .map(([name]) => name);
  if (health.ok) {
    els.analysisHealth.textContent = "Ready";
    els.analysisHealth.classList.remove("error");
  } else {
    els.analysisHealth.textContent = missing.length ? `Missing: ${missing.join(", ")}` : "Model unavailable";
    els.analysisHealth.classList.add("error");
  }
  setAnalysisControlsEnabled(Boolean(health.ok));
}

async function loadSavedAnalysis(entryId = state.selected?.id, silent = false) {
  if (!entryId) return;
  const payload = await apiJson(`/api/entries/${entryId}/schematic-analysis`);
  if (!payload.exists) {
    if (!silent) setAnalysisMessage("No saved schematic analysis for this entry.");
    return;
  }
  applyAnalysisBundle(payload);
  if (!silent) setAnalysisMessage("Loaded saved schematic analysis.");
}

async function analyzeSelected() {
  if (!state.selected) return;
  setAnalysisMessage("Running recognition...");
  setAnalysisControlsEnabled(false);
  try {
    const bundle = await apiJson(`/api/entries/${state.selected.id}/schematic-analysis`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ persist: true, include_image: false }),
    });
    applyAnalysisBundle(bundle);
    setAnalysisMessage("Recognition complete and saved.");
    await selectEntry(state.selected.id);
  } catch (error) {
    setAnalysisMessage(error.message, true);
  } finally {
    setAnalysisControlsEnabled(Boolean(state.analysisHealth?.ok));
  }
}

async function regenerateAnalysisNetlist() {
  if (!state.analysis) return;
  setAnalysisMessage("Regenerating netlist...");
  try {
    const payload = await apiJson("/api/schematic-analysis/regenerate-netlist", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        components: state.analysis.components || [],
        incidence_matrix: state.analysis.incidence_matrix || [],
        image_name: state.analysis.image_name || "schematic.png",
      }),
    });
    state.analysis.netlist = payload.netlist || "";
    state.analysis.vlm_graph = payload.vlm_graph || state.analysis.vlm_graph;
    els.analysisNetlist.value = state.analysis.netlist;
    setAnalysisMessage("Netlist regenerated from current labels.");
  } catch (error) {
    setAnalysisMessage(error.message, true);
  }
}

async function saveCurrentAnalysis() {
  if (!state.selected || !state.analysis) return;
  setAnalysisMessage("Saving labels...");
  state.analysis.netlist = els.analysisNetlist.value;
  const { image_png_base64: _imagePngBase64, ...payload } = state.analysis;
  try {
    await apiJson(`/api/entries/${state.selected.id}/schematic-analysis/save`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    setAnalysisMessage("Labels and detected netlist saved.");
    await selectEntry(state.selected.id);
  } catch (error) {
    setAnalysisMessage(error.message, true);
  }
}

function renderFiles(files, entryId) {
  if (!files.length) {
    els.fileList.innerHTML = '<div class="empty-state">No files found.</div>';
    return;
  }
  els.fileList.innerHTML = files
    .map((file) => {
      const label = file.type === "dir" ? `[dir] ${file.path}` : file.path;
      const action = file.text ? "Preview" : file.type === "file" ? "Open" : "";
      return `
        <button class="file-row" type="button" data-path="${escapeHtml(file.path)}" data-text="${file.text}" data-type="${file.type}">
          <span class="path">${escapeHtml(label)}</span>
          <span class="size">${escapeHtml(action || formatBytes(file.size))}</span>
        </button>
      `;
    })
    .join("");

  for (const row of els.fileList.querySelectorAll(".file-row")) {
    row.addEventListener("click", async () => {
      if (row.dataset.type === "dir") return;
      const path = row.dataset.path;
      if (row.dataset.text === "true") {
        const response = await fetch(`/api/read/${entryId}?path=${encodeURIComponent(path)}`);
        els.filePreview.textContent = response.ok ? await response.text() : "Unable to read file.";
      } else {
        window.open(`/entry-file/${entryId}/${path}`, "_blank", "noreferrer");
      }
    });
  }
}

async function loadEntries() {
  const response = await fetch("/api/entries");
  if (!response.ok) throw new Error("Failed to load entries");
  const payload = await response.json();
  state.entries = payload.entries || [];
  renderStats(payload);
  applyFilters();
  if (!state.selected && state.filtered.length) {
    await selectEntry(state.filtered[0].id);
  } else if (state.selected) {
    await selectEntry(state.selected.id);
  }
}

async function selectEntry(entryId) {
  const response = await fetch(`/api/entries/${entryId}`);
  if (!response.ok) throw new Error("Failed to load entry");
  const entry = await response.json();
  renderDetail(entry);
}

async function saveEntry(event) {
  event.preventDefault();
  if (!state.selected) return;
  els.saveMessage.textContent = "Saving...";
  const payload = {
    title: els.titleField.value,
    status: els.statusField.value,
    notes: els.notesField.value,
    classification: {
      topology: splitTags(els.topologyField.value),
      application: splitTags(els.applicationField.value),
      keywords: splitTags(els.keywordsField.value),
    },
  };
  const response = await fetch(`/api/entries/${state.selected.id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: "Save failed" }));
    els.saveMessage.textContent = error.error || "Save failed";
    return;
  }
  els.saveMessage.textContent = "Saved";
  await loadEntries();
}

function setTab(name) {
  state.tab = name;
  for (const button of document.querySelectorAll(".tab")) {
    button.classList.toggle("active", button.dataset.tab === name);
  }
  for (const panel of document.querySelectorAll(".tab-panel")) {
    panel.classList.toggle("active", panel.id === `${name}Tab`);
  }
}

function initEvents() {
  els.searchInput.addEventListener("input", () => {
    state.query = els.searchInput.value;
    applyFilters();
  });
  els.statusFilter.addEventListener("change", () => {
    state.status = els.statusFilter.value;
    applyFilters();
  });
  for (const button of document.querySelectorAll("[data-simulator]")) {
    button.addEventListener("click", () => {
      state.simulator = button.dataset.simulator;
      for (const other of document.querySelectorAll("[data-simulator]")) {
        other.classList.toggle("active", other === button);
      }
      applyFilters();
    });
  }
  for (const button of document.querySelectorAll(".tab")) {
    button.addEventListener("click", () => setTab(button.dataset.tab));
  }
  els.analysisImage.addEventListener("load", drawAnalysisOverlay);
  els.analysisOverlay.addEventListener("mousedown", (event) => {
    if (!state.analysis || !state.drawMode) return;
    const { ix, iy } = analysisPointFromEvent(event);
    state.addDrag = { x0: ix, y0: iy, x1: ix, y1: iy };
    event.preventDefault();
  });
  els.analysisOverlay.addEventListener("mousemove", (event) => {
    if (!state.addDrag) return;
    const { ix, iy } = analysisPointFromEvent(event);
    state.addDrag.x1 = ix;
    state.addDrag.y1 = iy;
    drawAnalysisOverlay();
  });
  async function endAnalysisDrag(event) {
    if (!state.addDrag) return;
    const drag = state.addDrag;
    state.addDrag = null;
    drawAnalysisOverlay();
    const dx = Math.abs(drag.x1 - drag.x0);
    const dy = Math.abs(drag.y1 - drag.y0);
    if (dx < 4 && dy < 4) {
      setAnalysisMessage("Drag a larger rectangle to add a box.", true);
      return;
    }
    try {
      await finalizeAnalysisBox(drag.x0, drag.y0, drag.x1, drag.y1);
    } catch (error) {
      setAnalysisMessage(error.message || String(error), true);
    }
    event.preventDefault();
  }
  els.analysisOverlay.addEventListener("mouseup", (event) => {
    if (state.drawMode && state.addDrag) endAnalysisDrag(event);
  });
  window.addEventListener("mouseup", (event) => {
    if (state.drawMode && state.addDrag && event.target !== els.analysisOverlay) endAnalysisDrag(event);
  });
  els.analysisOverlay.addEventListener("click", (event) => {
    if (state.suppressNextAnalysisClick) {
      state.suppressNextAnalysisClick = false;
      return;
    }
    if (state.drawMode || !state.analysis) return;
    const { ix, iy } = analysisPointFromEvent(event);
    const index = pickAnalysisDetection(ix, iy);
    if (index >= 0) {
      state.selectedComponent = index;
      renderAnalysisList();
      drawAnalysisOverlay();
    }
  });
  window.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && state.drawMode) {
      state.drawMode = false;
      state.addDrag = null;
      els.drawBoxButton.classList.remove("active");
      setAnalysisMessage("Draw mode cancelled.");
      drawAnalysisOverlay();
    }
  });
  window.addEventListener("resize", drawAnalysisOverlay);
  els.analyzeButton.addEventListener("click", analyzeSelected);
  els.loadAnalysisButton.addEventListener("click", () => loadSavedAnalysis());
  els.drawBoxButton.addEventListener("click", toggleAnalysisDrawMode);
  els.removeBoxButton.addEventListener("click", () => {
    removeSelectedAnalysisBox().catch((error) => setAnalysisMessage(error.message || String(error), true));
  });
  els.rebuildConnectivityButton.addEventListener("click", () => {
    rebuildAnalysisConnectivity().catch((error) => setAnalysisMessage(error.message || String(error), true));
  });
  els.regenerateNetlistButton.addEventListener("click", regenerateAnalysisNetlist);
  els.saveAnalysisButton.addEventListener("click", saveCurrentAnalysis);
  els.refreshButton.addEventListener("click", loadEntries);
  els.editForm.addEventListener("submit", saveEntry);
}

initEvents();
loadAnalysisRuntime().catch((error) => {
  state.analysisHealth = { ok: false };
  els.analysisHealth.textContent = error.message;
  els.analysisHealth.classList.add("error");
  setAnalysisControlsEnabled(false);
});
loadEntries().catch((error) => {
  els.entryList.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
});
