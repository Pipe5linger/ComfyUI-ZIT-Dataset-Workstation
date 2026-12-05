"""
Interactive Realism & Dermal Texture WebUI Reviewer
Lightweight FastAPI application to visually inspect sweep renders, 
view full resolution and native face crops side-by-side, 
and rank each configuration (Reject-0, 1-5).
"""

import os
import glob
import json
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from PIL import Image

from zit_paths import get_comfy_output_dir

app = FastAPI(title="Realism Sweep Ranker")

BASE_DIR = Path(__file__).resolve().parent
SWEEP_DIR = get_comfy_output_dir() / "EvalSweep"
CROP_DIR = BASE_DIR / "static" / "crops"
CROP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = BASE_DIR / "sweep_rankings.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rankings (
            filename TEXT PRIMARY KEY,
            scheduler TEXT,
            candidate TEXT,
            strength REAL,
            prompt TEXT,
            ranking INTEGER,
            notes TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


init_db()


def ensure_crop(img_path: Path, crop_path: Path):
    if crop_path.exists():
        return
    try:
        with Image.open(img_path) as img:
            w, h = img.size
            cx = w // 2
            cy = int(h * 0.38)
            crop_size = 512
            half = crop_size // 2
            x0 = max(0, min(w - crop_size, cx - half))
            y0 = max(0, min(h - crop_size, cy - half))
            crop = img.crop((x0, y0, x0 + crop_size, y0 + crop_size))
            crop.save(crop_path, quality=95)
    except Exception as e:
        print(f"Failed to generate crop for {img_path}: {e}")


@app.get("/api/items")
def get_items():
    images = glob.glob(str(SWEEP_DIR / "**" / "*.png"), recursive=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT filename, ranking, notes FROM rankings")
    saved_ranks = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
    conn.close()

    items = []
    for img_p in images:
        p = Path(img_p)
        fname = p.name
        rel_sched = p.parent.name
        clean_name = fname.replace("_00001_.png", "").replace(".png", "")
        parts = clean_name.split("_")
        
        if "T2_Champion" in rel_sched:
            prompt_type = "T2_Champion"
            candidate = "T2_Champion_Unified"
            try:
                strength = float(clean_name.rsplit('_s', 1)[1])
            except Exception:
                strength = 0.0
        elif "T2_Tournament" in rel_sched:
            # Tournament format: e.g. Body_Body_PAWG_s101
            prompt_type = "T2_Tournament"
            candidate = clean_name.rsplit('_s', 1)[0]
            try:
                strength = float(clean_name.rsplit('_s', 1)[1])
            except Exception:
                strength = 0.0
        elif "Recipe_" in clean_name:
            candidate = f"{parts[0]}_{parts[1]}_{parts[2]}"
            strength = 0.0
            prompt_type = "T2_Boudoir"
        else:
            candidate = parts[0]
            try:
                strength = float(parts[1]) if len(parts) > 1 and parts[1] not in ["daylight", "studio", "s0"] else 0.0
            except Exception:
                strength = 0.0
            prompt_type = "daylight" if "daylight" in clean_name else "studio"

        crop_fname = f"crop_{rel_sched}_{fname}"
        crop_path = CROP_DIR / crop_fname
        ensure_crop(p, crop_path)

        rank_val, notes_val = saved_ranks.get(fname, (None, ""))

        items.append({
            "filename": fname,
            "full_path": str(p),
            "crop_url": f"/crops/{crop_fname}",
            "full_url": f"/full/{rel_sched}/{fname}",
            "scheduler": rel_sched,
            "candidate": candidate,
            "strength": strength,
            "prompt": prompt_type,
            "ranking": rank_val,
            "notes": notes_val
        })

    # Sort items: Daylight first, then Studio; then Candidate, then Strength
    items.sort(key=lambda x: (x["prompt"], x["scheduler"], x["candidate"], x["strength"]))
    return items


@app.post("/api/rank")
def save_rank(data: dict = Body(...)):
    filename = data.get("filename")
    ranking = data.get("ranking")
    scheduler = data.get("scheduler")
    candidate = data.get("candidate")
    strength = data.get("strength")
    prompt = data.get("prompt")
    notes = data.get("notes", "")

    if filename is None or ranking is None:
        raise HTTPException(status_code=400, detail="Missing required fields")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO rankings (filename, scheduler, candidate, strength, prompt, ranking, notes, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(filename) DO UPDATE SET
            ranking=excluded.ranking,
            notes=excluded.notes,
            updated_at=CURRENT_TIMESTAMP
    """, (filename, scheduler, candidate, strength, prompt, ranking, notes))
    conn.commit()
    conn.close()
    return {"status": "success", "filename": filename, "ranking": ranking}


@app.get("/crops/{crop_name}")
def serve_crop(crop_name: str):
    p = CROP_DIR / crop_name
    if not p.exists():
        raise HTTPException(status_code=404, detail="Crop not found")
    return FileResponse(p)


@app.get("/full/{scheduler}/{filename}")
def serve_full(scheduler: str, filename: str):
    p = SWEEP_DIR / scheduler / filename
    if not p.exists():
        raise HTTPException(status_code=404, detail="Full image not found")
    return FileResponse(p)


@app.get("/", response_class=HTMLResponse)
def index_page():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Vespera Realism & Dermal Texture Ranker</title>
<style>
  :root {
    --bg-primary: #0f1117;
    --bg-card: #181c25;
    --border-color: #262c3a;
    --text-primary: #e6edf3;
    --text-muted: #8b949e;
    --accent: #6366f1;
    --accent-hover: #4f46e5;
    --reject: #ef4444;
    --star: #fbbf24;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background-color: var(--bg-primary);
    color: var(--text-primary);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    padding: 24px;
  }
  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 16px;
    margin-bottom: 24px;
  }
  h1 { font-size: 22px; font-weight: 600; display: flex; align-items: center; gap: 10px; }
  .badge { background: #232a3b; color: #a5b4fc; padding: 4px 10px; border-radius: 999px; font-size: 13px; }
  .filter-bar {
    display: flex;
    gap: 12px;
    align-items: center;
    flex-wrap: wrap;
    background: var(--bg-card);
    padding: 12px 18px;
    border-radius: 8px;
    border: 1px solid var(--border-color);
    margin-bottom: 24px;
  }
  .filter-group { display: flex; align-items: center; gap: 8px; font-size: 14px; }
  select, input {
    background: #0f1117;
    border: 1px solid var(--border-color);
    color: var(--text-primary);
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 14px;
    outline: none;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
    gap: 20px;
  }
  .card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: transform 0.15s ease, border-color 0.15s ease;
  }
  .card:hover {
    border-color: #3b4256;
    transform: translateY(-2px);
  }
  .img-container {
    position: relative;
    width: 100%;
    aspect-ratio: 1;
    background: #000;
    cursor: zoom-in;
  }
  .img-container img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .toggle-view-btn {
    position: absolute;
    top: 8px;
    right: 8px;
    background: rgba(15, 17, 23, 0.85);
    color: #fff;
    border: 1px solid var(--border-color);
    padding: 4px 8px;
    border-radius: 4px;
    font-size: 12px;
    cursor: pointer;
  }
  .card-body {
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    flex-grow: 1;
  }
  .card-header-info {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }
  .candidate-title { font-size: 16px; font-weight: 600; color: #fff; }
  .sched-tag { font-size: 12px; color: var(--text-muted); }
  .prompt-tag {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    padding: 2px 6px;
    border-radius: 4px;
    background: #232a3b;
    color: #94a3b8;
    align-self: flex-start;
  }
  .prompt-daylight { background: #1e3a5f; color: #60a5fa; }
  .prompt-studio { background: #3b2a54; color: #c084fc; }
  
  .rank-bar {
    display: flex;
    gap: 6px;
    margin-top: auto;
    padding-top: 10px;
    border-top: 1px solid var(--border-color);
  }
  .btn-rank {
    flex: 1;
    background: #212631;
    border: 1px solid var(--border-color);
    color: var(--text-primary);
    padding: 8px 0;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .btn-rank:hover { background: #2f3647; }
  .btn-reject { color: #f87171; }
  .btn-reject.active { background: var(--reject); color: #fff; border-color: var(--reject); }
  .btn-rank.active-star { background: #d97706; color: #fff; border-color: #f59e0b; }

  /* Modal Zoom View */
  .modal {
    display: none;
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    background: rgba(0,0,0,0.92);
    z-index: 1000;
    justify-content: center;
    align-items: center;
    cursor: zoom-out;
  }
  .modal img {
    max-width: 95vw;
    max-height: 95vh;
    object-fit: contain;
    border-radius: 6px;
    box-shadow: 0 10px 40px rgba(0,0,0,0.8);
  }
</style>
</head>
<body>

<header>
  <h1>🔍 Vespera Realism & Dermal Texture Matrix <span class="badge" id="count-badge">Loading...</span></h1>
  <div>
    <span style="font-size:13px; color:var(--text-muted);">Saved to <code>sweep_rankings.db</code></span>
  </div>
</header>

<div class="filter-bar">
  <div class="filter-group">
    <label>Prompt:</label>
    <select id="filter-prompt" onchange="renderGrid()">
      <option value="all">All Tiers & Environments</option>
      <option value="T2_Champion">👑 Tier 2: Champion Unified Stack (3 Seeds)</option>
      <option value="T2_Tournament">🏆 Tier 2: Candidate Tournament (Multi-Seed)</option>
      <option value="daylight">Tier 1: Daylight Window Candid</option>
      <option value="studio">Tier 1: Studio Headshot</option>
    </select>
  </div>
  <div class="filter-group">
    <label>Scheduler:</label>
    <select id="filter-sched" onchange="renderGrid()">
      <option value="all">All Schedulers</option>
      <option value="flowmatch">FlowMatch (Lumina-2)</option>
      <option value="simple_auraflow">Simple (AuraFlow)</option>
    </select>
  </div>
  <div class="filter-group">
    <label>Ranking:</label>
    <select id="filter-rank" onchange="renderGrid()">
      <option value="all">All Items</option>
      <option value="unranked">Unranked Only</option>
      <option value="ranked">Ranked Only</option>
      <option value="top">Top Ranked (4-5 Stars)</option>
      <option value="rejects">Rejects (0)</option>
    </select>
  </div>
</div>

<div class="grid" id="items-grid"></div>

<div class="modal" id="zoom-modal" onclick="closeModal()">
  <img id="modal-img" src="" alt="Full Resolution View">
</div>

<script>
let allItems = [];

async function loadData() {
  const res = await fetch('/api/items');
  allItems = await res.json();
  document.getElementById('count-badge').textContent = `${allItems.length} Renders`;
  renderGrid();
}

function renderGrid() {
  const pFilter = document.getElementById('filter-prompt').value;
  const sFilter = document.getElementById('filter-sched').value;
  const rFilter = document.getElementById('filter-rank').value;

  const filtered = allItems.filter(item => {
    if (pFilter !== 'all' && item.prompt !== pFilter) return false;
    if (sFilter !== 'all' && item.scheduler !== sFilter) return false;
    if (rFilter === 'unranked' && item.ranking !== null) return false;
    if (rFilter === 'ranked' && item.ranking === null) return false;
    if (rFilter === 'top' && (item.ranking === null || item.ranking < 4)) return false;
    if (rFilter === 'rejects' && item.ranking !== 0) return false;
    return true;
  });

  const grid = document.getElementById('items-grid');
  grid.innerHTML = '';

  filtered.forEach(item => {
    const card = document.createElement('div');
    card.className = 'card';

    const pClass = item.prompt === 'daylight' ? 'prompt-daylight' : 'prompt-studio';
    const isShowingCrop = true;

    card.innerHTML = `
      <div class="img-container">
        <img id="img-${item.filename}" src="${item.crop_url}" alt="${item.filename}" onclick="openModal('${item.full_url}')" data-crop="${item.crop_url}" data-full="${item.full_url}" data-mode="crop">
        <button class="toggle-view-btn" onclick="toggleView(event, '${item.filename}')">Full Frame</button>
      </div>
      <div class="card-body">
        <div class="card-header-info">
          <span class="candidate-title">${item.candidate} ${item.strength > 0 ? '@ ' + item.strength : ''}</span>
          <span class="sched-tag">${item.scheduler}</span>
        </div>
        <div class="${pClass} prompt-tag">${item.prompt === 'daylight' ? '☀️ Daylight Candid' : '🎙️ Studio Headshot'}</div>
        <div class="rank-bar">
          <button class="btn-rank btn-reject ${item.ranking === 0 ? 'active' : ''}" onclick="setRank('${item.filename}', 0)">Reject (0)</button>
          <button class="btn-rank ${item.ranking === 1 ? 'active-star' : ''}" onclick="setRank('${item.filename}', 1)">1★</button>
          <button class="btn-rank ${item.ranking === 2 ? 'active-star' : ''}" onclick="setRank('${item.filename}', 2)">2★</button>
          <button class="btn-rank ${item.ranking === 3 ? 'active-star' : ''}" onclick="setRank('${item.filename}', 3)">3★</button>
          <button class="btn-rank ${item.ranking === 4 ? 'active-star' : ''}" onclick="setRank('${item.filename}', 4)">4★</button>
          <button class="btn-rank ${item.ranking === 5 ? 'active-star' : ''}" onclick="setRank('${item.filename}', 5)">5★</button>
        </div>
      </div>
    `;
    grid.appendChild(card);
  });
}

function toggleView(e, fname) {
  e.stopPropagation();
  const img = document.getElementById(`img-${fname}`);
  const btn = e.target;
  if (img.dataset.mode === 'crop') {
    img.src = img.dataset.full;
    img.dataset.mode = 'full';
    btn.textContent = 'Face Crop';
  } else {
    img.src = img.dataset.crop;
    img.dataset.mode = 'crop';
    btn.textContent = 'Full Frame';
  }
}

async function setRank(filename, rank) {
  const item = allItems.find(x => x.filename === filename);
  if (!item) return;

  item.ranking = rank;
  renderGrid();

  await fetch('/api/rank', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      filename: item.filename,
      ranking: rank,
      scheduler: item.scheduler,
      candidate: item.candidate,
      strength: item.strength,
      prompt: item.prompt
    })
  });
}

function openModal(fullUrl) {
  const modal = document.getElementById('zoom-modal');
  const img = document.getElementById('modal-img');
  img.src = fullUrl;
  modal.style.display = 'flex';
}

function closeModal() {
  document.getElementById('zoom-modal').style.display = 'none';
}

loadData();
</script>
</body>
</html>
"""
    return HTMLResponse(content=html_content)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8199)

