import { app } from "../../scripts/app.js";

const SUPPORTED_NODES = ["TierLoRAStackRouter", "ZITHyperLoRALoader"];
const STYLE_ID = "vespera-tier-router-ui-styles";

const TIER_META = {
    T1: { short: "T1: Portraits", icon: "🎯", title: "Tier 1: Identity Anchors & High-End Editorial Portraits" },
    T2: { short: "T2: Boudoir", icon: "🔥", title: "Tier 2: Raw Anatomy, Intimate Boudoir & Seductive Curves" },
    T3: { short: "T3: Couture", icon: "👗", title: "Tier 3: High-Fashion Couture, Tailored Streetwear & Drape" },
    T4: { short: "T4: Spatial", icon: "🌐", title: "Tier 4: Dynamic Spatial, Architectural & Perspective" },
    T5: { short: "T5: Explicit", icon: "⛓️", title: "Tier 5: Explicit After-Hours, Haute Bondage & Uninhibited Poses" },
};

const TIER_OVERRIDE_MAP = {
    T1: "Tier 1: Portraits",
    T2: "Tier 2: Anatomy",
    T3: "Tier 3: Couture",
    T4: "Tier 4: Spatial",
    T5: "Tier 5: Explicit",
};

function injectStyles() {
    if (document.getElementById(STYLE_ID)) return;
    const style = document.createElement("style");
    style.id = STYLE_ID;
    style.textContent = `
        .vesp-router-root {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: rgba(13, 15, 22, 0.94);
            border: 1px solid rgba(168, 85, 247, 0.28);
            border-radius: 10px;
            padding: 10px;
            color: #f0f6fc;
            display: flex;
            flex-direction: column;
            gap: 8px;
            box-sizing: border-box;
            width: 100%;
            height: 100%;
            overflow: hidden;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.06), 0 6px 20px rgba(0,0,0,0.45);
            user-select: none;
        }
        .vesp-master-bar {
            background: linear-gradient(135deg, rgba(88, 28, 135, 0.35), rgba(30, 27, 75, 0.55));
            border: 1px solid rgba(192, 132, 252, 0.35);
            border-radius: 8px;
            padding: 8px 10px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }
        .vesp-master-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
        }
        .vesp-master-title {
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.4px;
            text-transform: uppercase;
            color: #e9d5ff;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .vesp-status-badge {
            font-size: 10px;
            font-weight: 600;
            padding: 2px 7px;
            border-radius: 999px;
            background: rgba(16, 185, 129, 0.16);
            color: #6ee7b7;
            border: 1px solid rgba(16, 185, 129, 0.35);
        }
        .vesp-status-badge.dirty {
            background: rgba(245, 158, 11, 0.18);
            color: #fcd34d;
            border-color: rgba(245, 158, 11, 0.45);
        }
        .vesp-master-controls {
            display: grid;
            grid-template-columns: auto 1fr auto auto;
            align-items: center;
            gap: 6px;
        }
        .vesp-master-split-container {
            display: flex;
            flex-direction: column;
            gap: 4px;
            margin-top: 6px;
            padding-top: 6px;
            border-top: 1px dashed rgba(192, 132, 252, 0.25);
        }
        .vesp-tabs {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 4px;
            background: rgba(20, 24, 34, 0.9);
            padding: 4px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.07);
        }
        .vesp-tab-btn {
            background: transparent;
            border: 1px solid transparent;
            color: #9ca3af;
            font-size: 11px;
            font-weight: 600;
            padding: 6px 4px;
            border-radius: 6px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 4px;
            transition: all 0.15s ease;
        }
        .vesp-tab-btn:hover {
            color: #f3f4f6;
            background: rgba(255, 255, 255, 0.05);
        }
        .vesp-tab-btn.active {
            background: linear-gradient(135deg, rgba(147, 51, 234, 0.45), rgba(79, 70, 229, 0.45));
            color: #ffffff;
            border-color: rgba(192, 132, 252, 0.5);
            box-shadow: 0 2px 8px rgba(147, 51, 234, 0.25);
        }
        .vesp-tab-count {
            font-size: 9px;
            padding: 1px 5px;
            border-radius: 99px;
            background: rgba(255,255,255,0.12);
            color: #e5e7eb;
        }
        .vesp-tier-header {
            font-size: 10.5px;
            color: #9ca3af;
            padding: 0 2px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .vesp-slots-list {
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 6px;
            padding-right: 3px;
            min-height: 150px;
        }
        .vesp-slots-list::-webkit-scrollbar {
            width: 5px;
        }
        .vesp-slots-list::-webkit-scrollbar-thumb {
            background: rgba(168, 85, 247, 0.35);
            border-radius: 4px;
        }
        .vesp-slot-card {
            background: rgba(24, 29, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 7px;
            padding: 7px 8px;
            display: flex;
            flex-direction: column;
            gap: 5px;
            transition: border-color 0.15s ease, opacity 0.15s ease;
        }
        .vesp-slot-card:hover {
            border-color: rgba(168, 85, 247, 0.35);
        }
        .vesp-slot-card.muted {
            opacity: 0.48;
            background: rgba(17, 20, 28, 0.6);
        }
        .vesp-slot-row-top {
            display: grid;
            grid-template-columns: auto 1fr auto auto;
            align-items: center;
            gap: 6px;
        }
        .vesp-slot-row-slider {
            display: grid;
            grid-template-columns: 38px 1fr 52px;
            align-items: center;
            gap: 6px;
        }
        .vesp-slider-label {
            font-size: 10px;
            font-weight: 600;
            color: #c084fc;
            text-transform: uppercase;
        }
        .vesp-select {
            background: #10131c;
            color: #f3f4f6;
            border: 1px solid rgba(255, 255, 255, 0.15);
            border-radius: 5px;
            padding: 4px 6px;
            font-size: 11px;
            width: 100%;
            outline: none;
            cursor: pointer;
        }
        .vesp-select:focus {
            border-color: #a855f7;
        }
        .vesp-range {
            width: 100%;
            accent-color: #a855f7;
            cursor: pointer;
            height: 5px;
        }
        .vesp-num {
            background: #10131c;
            color: #e9d5ff;
            border: 1px solid rgba(192, 132, 252, 0.25);
            border-radius: 4px;
            padding: 2px 4px;
            font-size: 11px;
            font-weight: 600;
            width: 50px;
            text-align: center;
            box-sizing: border-box;
        }
        .vesp-role-input {
            background: rgba(16, 19, 28, 0.65);
            color: #9ca3af;
            border: 1px dashed rgba(255, 255, 255, 0.08);
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
            width: 100%;
            box-sizing: border-box;
        }
        .vesp-role-input:focus {
            color: #f3f4f6;
            border-color: rgba(168, 85, 247, 0.4);
            outline: none;
        }
        .vesp-mini-btn {
            background: rgba(255, 255, 255, 0.07);
            color: #d1d5db;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.12s ease;
        }
        .vesp-mini-btn:hover {
            background: rgba(168, 85, 247, 0.25);
            color: #fff;
            border-color: rgba(192, 132, 252, 0.4);
        }
        .vesp-mini-btn.active {
            background: rgba(147, 51, 234, 0.38);
            color: #f3e8ff;
            border-color: rgba(192, 132, 252, 0.55);
        }
        .vesp-mini-btn.danger:hover {
            background: rgba(239, 68, 68, 0.28);
            color: #fca5a5;
            border-color: rgba(239, 68, 68, 0.5);
        }
        .vesp-footer {
            display: grid;
            grid-template-columns: auto auto 1fr;
            gap: 6px;
            padding-top: 4px;
            border-top: 1px solid rgba(255, 255, 255, 0.08);
        }
        .vesp-btn {
            padding: 6px 10px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
            cursor: pointer;
            border: 1px solid rgba(255, 255, 255, 0.14);
            background: rgba(30, 36, 50, 0.9);
            color: #e5e7eb;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 5px;
            transition: all 0.15s ease;
        }
        .vesp-btn:hover {
            background: rgba(45, 53, 72, 0.95);
            border-color: rgba(255, 255, 255, 0.25);
        }
        .vesp-btn.save {
            background: linear-gradient(135deg, #7e22ce, #4f46e5);
            border-color: rgba(192, 132, 252, 0.5);
            color: #ffffff;
        }
        .vesp-btn.save.dirty {
            background: linear-gradient(135deg, #d97706, #b45309);
            border-color: #fcd34d;
            box-shadow: 0 0 12px rgba(245, 158, 11, 0.35);
        }
        .vesp-btn.save.saved-flash {
            background: linear-gradient(135deg, #059669, #10b981);
            border-color: #6ee7b7;
        }
        .vesp-tier-lock-bar {
            background: rgba(30, 27, 75, 0.55);
            border: 1px solid rgba(168, 85, 247, 0.32);
            border-radius: 6px;
            padding: 4px 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            font-size: 10.5px;
        }
        .vesp-lock-indicator {
            display: flex;
            align-items: center;
            gap: 5px;
            color: #e2e8f0;
            font-weight: 500;
        }
        .vesp-lock-indicator.locked {
            color: #fca5a5;
            font-weight: 600;
        }
        .vesp-lock-btn {
            background: rgba(147, 51, 234, 0.3);
            border: 1px solid rgba(192, 132, 252, 0.45);
            color: #f3e8ff;
            font-size: 10px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.15s ease;
            white-space: nowrap;
        }
        .vesp-lock-btn:hover {
            background: rgba(147, 51, 234, 0.55);
            color: #ffffff;
            border-color: rgba(216, 180, 254, 0.8);
            box-shadow: 0 0 8px rgba(168, 85, 247, 0.4);
        }
        .vesp-lock-btn.unlock {
            background: rgba(239, 68, 68, 0.25);
            border-color: rgba(248, 113, 113, 0.5);
            color: #fecaca;
        }
        .vesp-lock-btn.unlock:hover {
            background: rgba(239, 68, 68, 0.45);
            border-color: #f87171;
            color: #ffffff;
        }
        .vesp-stack-mode-bar {
            background: rgba(17, 24, 39, 0.85);
            border: 1px solid rgba(168, 85, 247, 0.3);
            border-radius: 7px;
            padding: 5px 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            font-size: 10.5px;
        }
        .vesp-stack-mode-bar.unified {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(30, 27, 75, 0.65));
            border-color: rgba(52, 211, 153, 0.5);
        }
        .vesp-stack-mode-btn {
            background: rgba(147, 51, 234, 0.32);
            border: 1px solid rgba(192, 132, 252, 0.5);
            color: #f3e8ff;
            font-size: 10px;
            font-weight: 700;
            padding: 3px 9px;
            border-radius: 5px;
            cursor: pointer;
            transition: all 0.15s ease;
            white-space: nowrap;
        }
        .vesp-stack-mode-btn:hover {
            background: rgba(147, 51, 234, 0.58);
            color: #ffffff;
        }
        .vesp-stack-mode-btn.unified {
            background: rgba(16, 185, 129, 0.25);
            border-color: rgba(52, 211, 153, 0.6);
            color: #a7f3d0;
        }
        .vesp-stack-mode-btn.unified:hover {
            background: rgba(16, 185, 129, 0.45);
            color: #ffffff;
        }
        .vesp-tab-btn.unified-dim {
            opacity: 0.45;
            pointer-events: none;
        }
        .vesp-empty-msg {
            text-align: center;
            padding: 18px 8px;
            font-size: 11px;
            color: #6b7280;
            border: 1px dashed rgba(255,255,255,0.08);
            border-radius: 6px;
        }
    `;
    document.head.appendChild(style);
}

function groupLoRAs(lorasList) {
    const groups = {
        "👑 Vespera Master Checkpoints": [],
        "🍑 Body & Proportions": [],
        "✨ Detailers & Acutance": [],
        "🌙 Lighting & Atmosphere": [],
        "🧴 Skin & Realism": [],
        "🖤 Intimate & Hosiery (XXX)": [],
        "🧪 Experimental & Other": [],
    };
    for (const item of lorasList) {
        const lower = item.toLowerCase();
        if (lower.includes("vespera")) {
            groups["👑 Vespera Master Checkpoints"].push(item);
        } else if (item.startsWith("Body_") || lower.includes("slider") || lower.includes("hourglass")) {
            groups["🍑 Body & Proportions"].push(item);
        } else if (item.startsWith("Detailer_") || lower.includes("detail")) {
            groups["✨ Detailers & Acutance"].push(item);
        } else if (item.startsWith("Lighting_")) {
            groups["🌙 Lighting & Atmosphere"].push(item);
        } else if (item.startsWith("Skin_") || item.startsWith("Photo_")) {
            groups["🧴 Skin & Realism"].push(item);
        } else if (item.startsWith("XXX_")) {
            groups["🖤 Intimate & Hosiery (XXX)"].push(item);
        } else {
            groups["🧪 Experimental & Other"].push(item);
        }
    }
    return groups;
}

function populateLoRASelect(selectEl, availableLoras, selectedValue) {
    selectEl.innerHTML = "";
    const grouped = groupLoRAs(availableLoras);
    let found = false;

    for (const [groupLabel, items] of Object.entries(grouped)) {
        if (!items.length) continue;
        const optgroup = document.createElement("optgroup");
        optgroup.label = groupLabel;
        for (const lora of items) {
            const opt = document.createElement("option");
            opt.value = lora;
            opt.textContent = lora.replace(/\.safetensors$/i, "");
            if (lora === selectedValue) {
                opt.selected = true;
                found = true;
            }
            optgroup.appendChild(opt);
        }
        selectEl.appendChild(optgroup);
    }

    if (selectedValue && !found) {
        const fallbackOpt = document.createElement("option");
        fallbackOpt.value = selectedValue;
        fallbackOpt.textContent = `${selectedValue} (Custom)`;
        fallbackOpt.selected = true;
        selectEl.prepend(fallbackOpt);
    }
}

function stopCanvasInterference(el) {
    for (const evt of ["pointerdown", "mousedown", "wheel", "keydown", "contextmenu"]) {
        el.addEventListener(evt, (e) => e.stopPropagation());
    }
}

function buildRouterUI(node) {
    if (node.__vespera_ui_mounted) {
        const rw = node.widgets?.find((w) => w.name === "live_recipe_json");
        if (rw) {
            rw.computeSize = () => [0, -4];
            rw.draw = () => {};
            if (rw.inputEl) {
                rw.inputEl.style.display = "none";
                rw.inputEl.style.visibility = "hidden";
                rw.inputEl.style.height = "0px";
            }
        }
        if (typeof node.__vespera_refresh_recipe === "function") {
            node.__vespera_refresh_recipe();
        }
        return;
    }
    node.__vespera_ui_mounted = true;

    injectStyles();

    const state = {
        activeTab: "T1",
        recipe: null,
        availableLoras: [],
        hasUnsavedChanges: false,
        splitState: {}, // key: `${tier}_${idx}` -> boolean
        stageTimer: null,
        phase: "Phase 1",
        customPath: "",
        recipeFileLabel: "",
    };

    const root = document.createElement("div");
    root.className = "vesp-router-root";
    stopCanvasInterference(root);

    // 1. Pinned Master Identity Bar
    const masterBar = document.createElement("div");
    masterBar.className = "vesp-master-bar";

    const masterTop = document.createElement("div");
    masterTop.className = "vesp-master-top";

    const masterTitle = document.createElement("div");
    masterTitle.className = "vesp-master-title";
    masterTitle.innerHTML = `<span>👑 Master Identity Lock</span>`;

    const statusBadge = document.createElement("span");
    statusBadge.className = "vesp-status-badge";
    statusBadge.textContent = "Synced to JSON";

    masterTop.appendChild(masterTitle);
    masterTop.appendChild(statusBadge);

    const masterControls = document.createElement("div");
    masterControls.className = "vesp-master-controls";

    const masterToggle = document.createElement("input");
    masterToggle.type = "checkbox";
    masterToggle.checked = true;
    masterToggle.title = "Enable / Disable Master Identity LoRA";

    const masterSelect = document.createElement("select");
    masterSelect.className = "vesp-select";

    const masterWeightNum = document.createElement("input");
    masterWeightNum.type = "number";
    masterWeightNum.className = "vesp-num";
    masterWeightNum.step = "0.05";
    masterWeightNum.min = "-2.0";
    masterWeightNum.max = "2.5";
    masterWeightNum.value = "1.00";
    masterWeightNum.title = "Default Master Base Strength in Recipe JSON";

    const masterSplitBtn = document.createElement("button");
    masterSplitBtn.className = "vesp-mini-btn";
    masterSplitBtn.textContent = "M/C";
    masterSplitBtn.title = "Toggle independent Model vs. CLIP strength for Master Identity LoRA";

    masterControls.appendChild(masterToggle);
    masterControls.appendChild(masterSelect);
    masterControls.appendChild(masterWeightNum);
    masterControls.appendChild(masterSplitBtn);

    const masterSplitContainer = document.createElement("div");
    masterSplitContainer.className = "vesp-master-split-container";
    masterSplitContainer.style.display = "none";

    masterBar.appendChild(masterTop);
    masterBar.appendChild(masterControls);
    masterBar.appendChild(masterSplitContainer);
    root.appendChild(masterBar);

    // 2. Separate Tier Stacks ON/OFF Toggle Bar + Tier Tabs Bar
    const stackModeBar = document.createElement("div");
    stackModeBar.className = "vesp-stack-mode-bar";
    root.appendChild(stackModeBar);

    const tabsBar = document.createElement("div");
    tabsBar.className = "vesp-tabs";
    root.appendChild(tabsBar);

    // 2.5 Quick Tier Execution Lock Bar (Guarantees test renders match the tab being adjusted)
    const lockBar = document.createElement("div");
    lockBar.className = "vesp-tier-lock-bar";
    root.appendChild(lockBar);

    // 3. Tier Subtitle Bar
    const tierHeader = document.createElement("div");
    tierHeader.className = "vesp-tier-header";
    root.appendChild(tierHeader);

    // 4. Scrollable LoRA Slots List
    const slotsList = document.createElement("div");
    slotsList.className = "vesp-slots-list";
    root.appendChild(slotsList);

    // 5. Action Footer
    const footer = document.createElement("div");
    footer.className = "vesp-footer";

    const addSlotBtn = document.createElement("button");
    addSlotBtn.className = "vesp-btn";
    addSlotBtn.textContent = "+ Add LoRA";
    addSlotBtn.title = "Add a new LoRA slot to this tier";

    const revertBtn = document.createElement("button");
    revertBtn.className = "vesp-btn";
    revertBtn.textContent = "↺ Revert";
    revertBtn.title = "Discard unsaved test tweaks and reload tier_lora_recipes.json from disk";

    const saveBtn = document.createElement("button");
    saveBtn.className = "vesp-btn save";
    saveBtn.textContent = "💾 Save Recipe JSON";
    saveBtn.title = "Permanently save all tiers to data/tier_lora_recipes.json";

    footer.appendChild(addSlotBtn);
    footer.appendChild(revertBtn);
    footer.appendChild(saveBtn);
    root.appendChild(footer);

    // --- State Sync & API Helpers ---

    function getPhase() {
        try {
            const idx = node.inputs?.findIndex((i) => i.name === "phase_config");
            const linkId = idx >= 0 ? node.inputs[idx].link : null;
            if (linkId != null) {
                const link = app.graph.links[linkId];
                const origin = link ? app.graph.getNodeById(link.origin_id) : null;
                const w = origin?.widgets?.find((w) => w.name === "phase");
                if (w && w.value) return String(w.value);
            }
        } catch (e) { /* fall through */ }
        return "Phase 1";
    }

    function getCustomRecipePath() {
        const w = node.widgets?.find((w) => w.name === "custom_recipe_path");
        return w && w.value ? String(w.value).trim() : "";
    }

    function hasPhaseConfigLink() {
        const idx = node.inputs?.findIndex((i) => i.name === "phase_config");
        return idx >= 0 && node.inputs[idx].link != null;
    }

    function getRecipeJsonWidget() {
        const w = node.widgets?.find((w) => w.name === "live_recipe_json");
        if (w) {
            w.computeSize = () => [0, -4];
            w.draw = () => {};
            if (w.inputEl) {
                w.inputEl.style.display = "none";
                w.inputEl.style.visibility = "hidden";
                w.inputEl.style.height = "0px";
            }
        }
        return w;
    }

    function getTierOverrideWidget() {
        return node.widgets?.find((w) => w.name === "tier_override");
    }

    function syncToNodeWidget() {
        if (!state.recipe) return;
        const rw = getRecipeJsonWidget();
        if (rw) {
            rw.value = JSON.stringify(state.recipe);
        }
        if (node.setDirtyCanvas) {
            node.setDirtyCanvas(true, true);
        }
    }

    function updateStatusUI() {
        if (state.hasUnsavedChanges) {
            statusBadge.textContent = "● Live Test (Unsaved)";
            statusBadge.classList.add("dirty");
            saveBtn.classList.add("dirty");
            saveBtn.textContent = "💾 Save Tweaks to JSON *";
        } else {
            statusBadge.textContent = "✓ Synced to JSON";
            statusBadge.classList.remove("dirty");
            saveBtn.classList.remove("dirty");
            saveBtn.textContent = "💾 Save Recipe JSON";
        }
    }

    function scheduleStageUpdate() {
        state.hasUnsavedChanges = true;
        syncToNodeWidget();
        updateStatusUI();
        if (state.stageTimer) clearTimeout(state.stageTimer);
        state.stageTimer = setTimeout(async () => {
            try {
                await fetch("/vespera/tier_recipes/stage", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ recipe: state.recipe, phase: state.phase, custom_path: state.customPath }),
                });
            } catch (err) {
                console.error("[Vespera Router UI] Failed staging recipe:", err);
            }
        }, 120);
    }

    function renderTierLockBar() {
        lockBar.innerHTML = "";
        const tow = getTierOverrideWidget();
        const currentOverride = tow ? tow.value : "Auto (From Tag)";
        const activeTabTarget = TIER_OVERRIDE_MAP[state.activeTab] || state.activeTab;

        const isCurrentTabLocked = currentOverride === activeTabTarget;
        const isAnyLocked = currentOverride && currentOverride !== "Auto (From Tag)";

        const indicator = document.createElement("div");
        indicator.className = `vesp-lock-indicator ${isAnyLocked ? "locked" : ""}`;

        if (isCurrentTabLocked) {
            indicator.innerHTML = `<span>🔒 Mode: <b>Locked to ${state.activeTab}</b> (Testing)</span>`;
        } else if (isAnyLocked) {
            const shortName = currentOverride.split(":")[0];
            indicator.innerHTML = `<span>🔒 Mode: Locked to <b>${shortName}</b></span>`;
        } else {
            indicator.innerHTML = `<span>🌐 Mode: <b>Auto Sweep</b> (Tag-Driven)</span>`;
        }

        const actionBtn = document.createElement("button");
        actionBtn.className = `vesp-lock-btn ${isAnyLocked ? "unlock" : ""}`;

        if (isCurrentTabLocked) {
            actionBtn.textContent = "↩ Return to Auto";
            actionBtn.title = "Switch back to dynamic automatic sweep routing driven by the tag";
            actionBtn.addEventListener("click", () => {
                if (tow) {
                    tow.value = "Auto (From Tag)";
                    if (tow.callback) tow.callback(tow.value);
                    if (node.setDirtyCanvas) node.setDirtyCanvas(true, true);
                }
                renderTierLockBar();
            });
        } else {
            actionBtn.textContent = `🎯 Lock Render to ${state.activeTab}`;
            actionBtn.title = `Force all upcoming test renders to execute ${state.activeTab} so your live slider tweaks apply immediately!`;
            actionBtn.addEventListener("click", () => {
                if (tow) {
                    tow.value = activeTabTarget;
                    if (tow.callback) tow.callback(tow.value);
                    if (node.setDirtyCanvas) node.setDirtyCanvas(true, true);
                }
                renderTierLockBar();
            });
        }

        lockBar.appendChild(indicator);
        lockBar.appendChild(actionBtn);
    }

    function isSeparateTierStacks() {
        return state.recipe?.separate_tier_stacks !== false;
    }

    function getEffectiveEditTier() {
        if (isSeparateTierStacks()) return state.activeTab;
        return state.recipe?.unified_source_tier || "T1";
    }

    function renderStackModeBar() {
        stackModeBar.innerHTML = "";
        const separate = isSeparateTierStacks();
        const unifiedSrc = state.recipe?.unified_source_tier || "T1";
        stackModeBar.className = `vesp-stack-mode-bar ${separate ? "" : "unified"}`;

        const label = document.createElement("div");
        label.className = "vesp-lock-indicator";
        if (separate) {
            label.innerHTML = `<span>🔀 Tier Stacks: <b style="color:#d8b4fe;">ON</b> (Separate T1–T5)</span>`;
        } else {
            label.innerHTML = `<span>🔗 Tier Stacks: <b style="color:#6ee7b7;">OFF</b> (1 Unified Stack → All Tiers)</span>`;
        }

        const toggleBtn = document.createElement("button");
        toggleBtn.className = `vesp-stack-mode-btn ${separate ? "" : "unified"}`;
        toggleBtn.textContent = separate ? "🔗 Separate Stacks: ON → Switch OFF" : "🔀 Separate Stacks: OFF → Switch ON";
        toggleBtn.title = separate
            ? "Switch OFF separate per-tier stacks so one single LoRA stack applies across all tiers (T1–T5)"
            : "Switch ON separate per-tier stacks so T1–T5 each use their own independent LoRA list";
        toggleBtn.addEventListener("click", () => {
            if (!state.recipe) return;
            if (separate) {
                const tiers = state.recipe.tiers || {};
                const curHasSlots = (tiers[state.activeTab]?.loras || []).length > 0;
                const firstPopulated = Object.keys(TIER_META).find((k) => (tiers[k]?.loras || []).length > 0) || "T1";
                state.recipe.unified_source_tier = curHasSlots ? state.activeTab : firstPopulated;
                state.recipe.separate_tier_stacks = false;
                state.activeTab = state.recipe.unified_source_tier;
            } else {
                state.recipe.separate_tier_stacks = true;
            }
            renderAll();
            scheduleStageUpdate();
        });

        stackModeBar.appendChild(label);
        stackModeBar.appendChild(toggleBtn);
    }

    function renderTabs() {
        tabsBar.innerHTML = "";
        const tiers = state.recipe?.tiers || {};
        const separate = isSeparateTierStacks();
        const unifiedSrc = state.recipe?.unified_source_tier || "T1";

        for (const [tKey, meta] of Object.entries(TIER_META)) {
            const btn = document.createElement("button");
            const isUnifiedSource = !separate && tKey === unifiedSrc;
            const isActive = separate ? state.activeTab === tKey : isUnifiedSource;
            btn.className = `vesp-tab-btn ${isActive ? "active" : ""} ${!separate && !isUnifiedSource ? "unified-dim" : ""}`;

            const displayTier = separate ? tKey : unifiedSrc;
            const loras = tiers[displayTier]?.loras || [];
            const enabledCount = loras.filter((l) => l.enabled !== false).length;

            btn.innerHTML = `
                <span>${separate ? meta.icon : "🔗"} ${tKey}</span>
                <span class="vesp-tab-count">${enabledCount}/${loras.length}</span>
            `;
            btn.title = separate ? meta.title : `Unified Mode: ${tKey} uses ${unifiedSrc}'s stack`;
            btn.addEventListener("click", () => {
                if (!separate) return;
                state.activeTab = tKey;
                renderAll();
            });
            tabsBar.appendChild(btn);
        }
    }

    function renderMasterBar() {
        const m = state.recipe?.master_identity || {
            lora: "Vespera_ZIT_Phase_2_.safetensors",
            default_strength_model: 1.0,
            default_strength_clip: 1.0,
            enabled: true,
        };
        masterToggle.checked = m.enabled !== false;
        populateLoRASelect(masterSelect, state.availableLoras, m.lora);

        const sm = m.default_strength_model ?? 1.0;
        const sc = m.default_strength_clip ?? 1.0;
        const isMasterSplit = state.splitState["__master__"] || (sm !== sc);

        masterWeightNum.value = Number(sm).toFixed(2);
        masterSplitBtn.className = "vesp-mini-btn" + (isMasterSplit ? " active" : "");

        if (!isMasterSplit) {
            masterWeightNum.style.display = "";
            masterSplitContainer.style.display = "none";
            masterSplitContainer.innerHTML = "";
        } else {
            masterWeightNum.style.display = "none";
            masterSplitContainer.style.display = "flex";
            masterSplitContainer.innerHTML = "";

            for (const [field, labelText] of [
                ["default_strength_model", "MDL"],
                ["default_strength_clip", "CLIP"],
            ]) {
                const sliderRow = document.createElement("div");
                sliderRow.className = "vesp-slot-row-slider";

                const lbl = document.createElement("span");
                lbl.className = "vesp-slider-label";
                lbl.textContent = labelText;

                const range = document.createElement("input");
                range.type = "range";
                range.className = "vesp-range";
                range.min = "-1.50";
                range.max = "2.50";
                range.step = "0.01";
                range.value = String(m[field] ?? 1.0);

                const num = document.createElement("input");
                num.type = "number";
                num.className = "vesp-num";
                num.min = "-2.00";
                num.max = "3.00";
                num.step = "0.01";
                num.value = Number(m[field] ?? 1.0).toFixed(2);

                range.addEventListener("input", () => {
                    const v = parseFloat(range.value) || 0.0;
                    m[field] = Number(v.toFixed(2));
                    num.value = v.toFixed(2);
                    scheduleStageUpdate();
                });

                num.addEventListener("change", () => {
                    const v = parseFloat(num.value) || 0.0;
                    m[field] = Number(v.toFixed(2));
                    range.value = String(v);
                    num.value = v.toFixed(2);
                    scheduleStageUpdate();
                });

                sliderRow.appendChild(lbl);
                sliderRow.appendChild(range);
                sliderRow.appendChild(num);
                masterSplitContainer.appendChild(sliderRow);
            }
        }
    }

    masterSplitBtn.addEventListener("click", () => {
        const m = state.recipe?.master_identity || {};
        const sm = m.default_strength_model ?? 1.0;
        const sc = m.default_strength_clip ?? 1.0;
        const curSplit = state.splitState["__master__"] || (sm !== sc);
        state.splitState["__master__"] = !curSplit;
        if (curSplit) {
            // Merging back
            m.default_strength_clip = m.default_strength_model;
        }
        renderMasterBar();
        scheduleStageUpdate();
    });

    masterToggle.addEventListener("change", () => {
        if (!state.recipe) return;
        state.recipe.master_identity = state.recipe.master_identity || {};
        state.recipe.master_identity.enabled = masterToggle.checked;
        scheduleStageUpdate();
    });

    masterSelect.addEventListener("change", () => {
        if (!state.recipe) return;
        state.recipe.master_identity = state.recipe.master_identity || {};
        state.recipe.master_identity.lora = masterSelect.value;
        scheduleStageUpdate();
    });

    masterWeightNum.addEventListener("change", () => {
        if (!state.recipe) return;
        const val = parseFloat(masterWeightNum.value) || 0.0;
        state.recipe.master_identity = state.recipe.master_identity || {};
        state.recipe.master_identity.default_strength_model = Number(val.toFixed(2));
        state.recipe.master_identity.default_strength_clip = Number(val.toFixed(2));
        masterWeightNum.value = val.toFixed(2);
        scheduleStageUpdate();
    });

    function renderActiveTierSlots() {
        slotsList.innerHTML = "";
        const separate = isSeparateTierStacks();
        const tKey = getEffectiveEditTier();
        const meta = TIER_META[tKey];
        const tierObj = state.recipe?.tiers?.[tKey];

        tierHeader.innerHTML = separate
            ? `<span style="font-weight:600; color:#d8b4fe;">${meta.icon} ${meta.short}</span><span>${(tierObj?.loras || []).length} LoRA slot(s)</span>`
            : `<span style="font-weight:600; color:#6ee7b7;">🔗 Unified Stack (All Tiers T1–T5 · Source: ${tKey})</span><span>${(tierObj?.loras || []).length} LoRA slot(s)</span>`;

        if (!tierObj || !Array.isArray(tierObj.loras) || tierObj.loras.length === 0) {
            const empty = document.createElement("div");
            empty.className = "vesp-empty-msg";
            empty.textContent = `No secondary LoRAs in ${tKey}. Click "+ Add LoRA" below to add one.`;
            slotsList.appendChild(empty);
            return;
        }

        tierObj.loras.forEach((slot, idx) => {
            const splitKey = `${tKey}_${idx}`;
            const hasDiffWeights = Math.abs((slot.strength_model ?? 1.0) - (slot.strength_clip ?? 1.0)) > 0.001;
            const isSplit = state.splitState[splitKey] ?? hasDiffWeights;

            const card = document.createElement("div");
            card.className = `vesp-slot-card ${slot.enabled === false ? "muted" : ""}`;

            // Top Row: Checkbox | Dropdown | M/C Split Btn | Remove Btn
            const topRow = document.createElement("div");
            topRow.className = "vesp-slot-row-top";

            const enableChk = document.createElement("input");
            enableChk.type = "checkbox";
            enableChk.checked = slot.enabled !== false;
            enableChk.title = "Enable or mute this LoRA slot";
            enableChk.addEventListener("change", () => {
                slot.enabled = enableChk.checked;
                card.classList.toggle("muted", !slot.enabled);
                renderTabs();
                scheduleStageUpdate();
            });

            const loraSelect = document.createElement("select");
            loraSelect.className = "vesp-select";
            populateLoRASelect(loraSelect, state.availableLoras, slot.lora);
            loraSelect.addEventListener("change", () => {
                slot.lora = loraSelect.value;
                scheduleStageUpdate();
            });

            const splitBtn = document.createElement("button");
            splitBtn.className = `vesp-mini-btn ${isSplit ? "active" : ""}`;
            splitBtn.textContent = "M/C";
            splitBtn.title = "Toggle independent Model vs. CLIP strength sliders";
            splitBtn.addEventListener("click", () => {
                state.splitState[splitKey] = !isSplit;
                renderActiveTierSlots();
            });

            const removeBtn = document.createElement("button");
            removeBtn.className = "vesp-mini-btn danger";
            removeBtn.textContent = "✕";
            removeBtn.title = "Remove this LoRA slot";
            removeBtn.addEventListener("click", () => {
                tierObj.loras.splice(idx, 1);
                renderAll();
                scheduleStageUpdate();
            });

            topRow.appendChild(enableChk);
            topRow.appendChild(loraSelect);
            topRow.appendChild(splitBtn);
            topRow.appendChild(removeBtn);
            card.appendChild(topRow);

            // Slider Row(s)
            if (!isSplit) {
                const sliderRow = document.createElement("div");
                sliderRow.className = "vesp-slot-row-slider";

                const lbl = document.createElement("span");
                lbl.className = "vesp-slider-label";
                lbl.textContent = "STR";

                const range = document.createElement("input");
                range.type = "range";
                range.className = "vesp-range";
                range.min = "-1.50";
                range.max = "2.50";
                range.step = "0.01";
                range.value = String(slot.strength_model ?? 0.25);

                const num = document.createElement("input");
                num.type = "number";
                num.className = "vesp-num";
                num.min = "-2.00";
                num.max = "3.00";
                num.step = "0.01";
                num.value = Number(slot.strength_model ?? 0.25).toFixed(2);

                range.addEventListener("input", () => {
                    const v = parseFloat(range.value) || 0.0;
                    slot.strength_model = Number(v.toFixed(2));
                    slot.strength_clip = Number(v.toFixed(2));
                    num.value = v.toFixed(2);
                    scheduleStageUpdate();
                });

                num.addEventListener("change", () => {
                    const v = parseFloat(num.value) || 0.0;
                    slot.strength_model = Number(v.toFixed(2));
                    slot.strength_clip = Number(v.toFixed(2));
                    range.value = String(v);
                    num.value = v.toFixed(2);
                    scheduleStageUpdate();
                });

                sliderRow.appendChild(lbl);
                sliderRow.appendChild(range);
                sliderRow.appendChild(num);
                card.appendChild(sliderRow);
            } else {
                // Separate Model & CLIP Sliders
                for (const [field, labelText] of [
                    ["strength_model", "MDL"],
                    ["strength_clip", "CLIP"],
                ]) {
                    const sliderRow = document.createElement("div");
                    sliderRow.className = "vesp-slot-row-slider";

                    const lbl = document.createElement("span");
                    lbl.className = "vesp-slider-label";
                    lbl.textContent = labelText;

                    const range = document.createElement("input");
                    range.type = "range";
                    range.className = "vesp-range";
                    range.min = "-1.50";
                    range.max = "2.50";
                    range.step = "0.01";
                    range.value = String(slot[field] ?? 0.25);

                    const num = document.createElement("input");
                    num.type = "number";
                    num.className = "vesp-num";
                    num.min = "-2.00";
                    num.max = "3.00";
                    num.step = "0.01";
                    num.value = Number(slot[field] ?? 0.25).toFixed(2);

                    range.addEventListener("input", () => {
                        const v = parseFloat(range.value) || 0.0;
                        slot[field] = Number(v.toFixed(2));
                        num.value = v.toFixed(2);
                        scheduleStageUpdate();
                    });

                    num.addEventListener("change", () => {
                        const v = parseFloat(num.value) || 0.0;
                        slot[field] = Number(v.toFixed(2));
                        range.value = String(v);
                        num.value = v.toFixed(2);
                        scheduleStageUpdate();
                    });

                    sliderRow.appendChild(lbl);
                    sliderRow.appendChild(range);
                    sliderRow.appendChild(num);
                    card.appendChild(sliderRow);
                }
            }

            // Role / Note Input
            const roleInput = document.createElement("input");
            roleInput.type = "text";
            roleInput.className = "vesp-role-input";
            roleInput.placeholder = "Role / purpose note (optional)...";
            roleInput.value = slot.role || "";
            roleInput.addEventListener("change", () => {
                slot.role = roleInput.value.trim();
                scheduleStageUpdate();
            });
            card.appendChild(roleInput);

            slotsList.appendChild(card);
        });
    }

    function renderAll() {
        if (!state.recipe) return;
        renderMasterBar();
        renderStackModeBar();
        renderTabs();
        renderTierLockBar();
        renderActiveTierSlots();
        updateStatusUI();
    }

    // --- Footer Button Handlers ---

    addSlotBtn.addEventListener("click", () => {
        if (!state.recipe) return;
        const tKey = getEffectiveEditTier();
        state.recipe.tiers = state.recipe.tiers || {};
        state.recipe.tiers[tKey] = state.recipe.tiers[tKey] || {
            name: TIER_META[tKey].title,
            description: "",
            loras: [],
        };
        const defaultLora =
            state.availableLoras.find((l) => l.startsWith("Body_")) ||
            state.availableLoras[0] ||
            "Body_SkinnyVoluptousSlider_v5.1.safetensors";

        state.recipe.tiers[tKey].loras.push({
            lora: defaultLora,
            strength_model: 0.25,
            strength_clip: 0.25,
            enabled: true,
            role: "custom tier modifier",
        });
        renderAll();
        scheduleStageUpdate();
    });

    revertBtn.addEventListener("click", async () => {
        try {
            const res = await fetch("/vespera/tier_recipes/revert", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ phase: state.phase, custom_path: state.customPath }),
            });
            const data = await res.json();
            if (data.status === "ok") {
                state.recipe = data.recipe;
                state.hasUnsavedChanges = false;
                syncToNodeWidget();
                renderAll();
            }
        } catch (err) {
            console.error("[Vespera Router UI] Failed reverting recipe:", err);
        }
    });

    saveBtn.addEventListener("click", async () => {
        if (!state.recipe) return;
        try {
            const res = await fetch("/vespera/tier_recipes/save", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ recipe: state.recipe, phase: state.phase, custom_path: state.customPath }),
            });
            const data = await res.json();
            if (data.status === "ok") {
                state.recipe = data.recipe;
                state.hasUnsavedChanges = false;
                if (data.recipe_file) state.recipeFileLabel = data.recipe_file;
                syncToNodeWidget();
                updateStatusUI();
                saveBtn.classList.add("saved-flash");
                saveBtn.textContent = `✅ Saved to ${data.recipe_file || "recipe JSON"}!`;
                setTimeout(() => {
                    saveBtn.classList.remove("saved-flash");
                    updateStatusUI();
                }, 1800);
            }
        } catch (err) {
            console.error("[Vespera Router UI] Failed saving recipe:", err);
        }
    });

    // --- Initial Fetch from Server ---
    async function loadInitialData() {
        try {
            const q = `phase=${encodeURIComponent(state.phase)}&custom_path=${encodeURIComponent(state.customPath || "")}`;
            const res = await fetch(`/vespera/tier_recipes?${q}`);
            if (res.ok) {
                const data = await res.json();
                if (data.status === "ok") {
                    state.recipe = data.recipe;
                    state.availableLoras = data.available_loras || [];
                    state.hasUnsavedChanges = Boolean(data.has_unsaved_changes);
                    state.recipeFileLabel = data.recipe_file || "";
                    if (state.recipe?.separate_tier_stacks === false && state.recipe?.unified_source_tier) {
                        state.activeTab = state.recipe.unified_source_tier;
                    }
                    syncToNodeWidget();
                    renderAll();
                    return;
                }
            }
        } catch (err) {
            console.warn("[Vespera Router UI] Server fetch error:", err);
        }

        // Fallback: load directly from live_recipe_json widget embedded in node
        try {
            const rw = getRecipeJsonWidget();
            if (rw && rw.value) {
                const parsed = typeof rw.value === "string" ? JSON.parse(rw.value) : rw.value;
                state.recipe = parsed;
                syncToNodeWidget();
                renderAll();
                return;
            }
        } catch (e) {
            console.error("[Vespera Router UI] Widget fallback failed:", e);
        }

        slotsList.innerHTML = `<div class="vesp-empty-msg">Failed connecting to /vespera/tier_recipes endpoint.</div>`;
    }

    function applyPhaseBadge() {
        let badgeLabel = state.phase;
        if (state.customPath) {
            const base = state.customPath.split(/[\\/]/).pop() || state.customPath;
            badgeLabel = base.replace(/\.json$/i, "");
        } else if (!hasPhaseConfigLink()) {
            badgeLabel = "Standalone Inference";
        }
        masterTitle.innerHTML = `<span>👑 Master Identity Lock</span><span style="margin-left:6px;color:#fcd34d;">· ${badgeLabel}</span>`;
    }

    function checkAndReloadRecipe() {
        const ph = getPhase();
        const cp = getCustomRecipePath();
        if (ph !== state.phase || cp !== state.customPath) {
            state.phase = ph;
            state.customPath = cp;
            applyPhaseBadge();
            loadInitialData();
        }
    }
    node.__vespera_refresh_recipe = checkAndReloadRecipe;

    applyPhaseBadge();
    setInterval(checkAndReloadRecipe, 700);

    const domWidget = node.addDOMWidget("vespera_tier_router_ui", "div", root, {
        serialize: false,
        getMinHeight: () => 390,
        getMaxHeight: () => 620,
    });
    domWidget.serialize = false;

    if (node.size[0] < 500 || node.size[1] < 560) {
        node.setSize([Math.max(node.size[0], 520), Math.max(node.size[1], 580)]);
    }

    state.phase = getPhase();
    state.customPath = getCustomRecipePath();
    applyPhaseBadge();
    loadInitialData();
}

app.registerExtension({
    name: "Vespera.TierLoRAStackRouterUI",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!SUPPORTED_NODES.includes(nodeData.name)) return;

        const origOnNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const res = origOnNodeCreated ? origOnNodeCreated.apply(this, arguments) : undefined;
            try {
                buildRouterUI(this);
            } catch (e) {
                console.error("[Vespera.TierLoRAStackRouterUI] Error building UI:", e);
            }
            return res;
        };

        const origOnConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function () {
            const res = origOnConfigure ? origOnConfigure.apply(this, arguments) : undefined;
            try {
                buildRouterUI(this);
            } catch (e) {
                console.error("[Vespera.TierLoRAStackRouterUI] Error in onConfigure:", e);
            }
            return res;
        };
    },
});
