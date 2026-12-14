import base64
import io
import json
import os
import tempfile
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image
from stego_vault_glass import (
    TRANSLATIONS,
    extract_payload_from_image,
    get_image_capacity,
    hide_payload_in_image,
)

HOST = "127.0.0.1"
PORT = 8765

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<title>STEGO VAULT // Glassmorphism</title>
<style>
  :root {
    --bg: #070b18;
    --glass: rgba(255, 255, 255, 0.06);
    --glass-strong: rgba(15, 23, 42, 0.55);
    --border: rgba(255, 255, 255, 0.16);
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #7c3aed;
    --accent-hover: #6d28d9;
    --cyan: #38bdf8;
    --teal: #10b981;
    --danger: #f43f5e;
    --amber: #fbbf24;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 24px 16px;
    overflow-x: hidden;
    position: relative;
  }
  .orb {
    position: fixed;
    border-radius: 50%;
    filter: blur(110px);
    opacity: 0.55;
    z-index: 0;
    pointer-events: none;
    animation: float 14s ease-in-out infinite alternate;
  }
  .orb-1 { width: 420px; height: 420px; background: #7c3aed; top: -110px; left: -90px; }
  .orb-2 { width: 380px; height: 380px; background: #0ea5e9; top: -60px; right: -80px; animation-delay: -4s; }
  .orb-3 { width: 440px; height: 440px; background: #10b981; bottom: -140px; right: 12%; animation-delay: -8s; }
  .orb-4 { width: 340px; height: 340px; background: #a855f7; bottom: -100px; left: 8%; animation-delay: -2s; }
  @keyframes float {
    from { transform: translate(0, 0) scale(1); }
    to { transform: translate(24px, 18px) scale(1.06); }
  }

  .app {
    position: relative;
    z-index: 1;
    width: 100%;
    max-width: 740px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .glass {
    background: var(--glass);
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid var(--border);
    border-radius: 20px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.14);
  }
  .header {
    padding: 16px 22px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }
  .brand h1 { font-size: 20px; letter-spacing: 0.6px; }
  .brand p { font-size: 12px; color: var(--cyan); margin-top: 2px; }
  .lang-switch {
    display: flex;
    gap: 4px;
    background: rgba(10, 15, 30, 0.65);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 4px;
  }
  .lang-btn {
    border: none;
    background: transparent;
    color: var(--muted);
    font-weight: 700;
    font-size: 12px;
    padding: 6px 12px;
    border-radius: 8px;
    cursor: pointer;
    transition: 0.2s;
  }
  .lang-btn.active { background: var(--accent); color: #fff; }

  .tabs {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    padding: 6px;
    border-radius: 16px;
  }
  .tab-btn {
    border: none;
    background: transparent;
    color: var(--muted);
    font-weight: 700;
    font-size: 14px;
    padding: 11px;
    border-radius: 12px;
    cursor: pointer;
    transition: 0.2s;
  }
  .tab-btn.active-hide { background: var(--accent); color: #fff; }
  .tab-btn.active-extract { background: var(--teal); color: #051419; }

  .card {
    padding: 22px;
    background: var(--glass-strong);
  }
  .card.drag-over {
    border-color: var(--cyan);
    box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.35), 0 20px 50px rgba(0, 0, 0, 0.45);
  }
  .field { margin-bottom: 14px; }
  .field label {
    display: block;
    font-size: 12.5px;
    font-weight: 600;
    margin-bottom: 6px;
    color: var(--text);
  }
  .row { display: flex; gap: 8px; align-items: center; }
  .row > input { min-width: 0; flex: 1; }
  .seed-actions { display: flex; gap: 8px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  input[type="text"], input[type="password"], textarea {
    width: 100%;
    background: rgba(8, 13, 28, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 12px;
    color: #fff;
    font-family: "Consolas", monospace;
    font-size: 13px;
    padding: 10px 12px;
    outline: none;
    transition: 0.2s;
  }
  input:focus, textarea:focus { border-color: var(--cyan); }
  textarea { resize: vertical; min-height: 86px; }

  .btn {
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(255, 255, 255, 0.1);
    color: #fff;
    font-weight: 600;
    font-size: 13px;
    padding: 10px 14px;
    border-radius: 12px;
    cursor: pointer;
    white-space: nowrap;
    transition: 0.2s;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.18); }
  .btn-primary {
    width: 100%;
    background: linear-gradient(135deg, #7c3aed, #6366f1);
    border: none;
    padding: 13px;
    font-size: 14px;
    font-weight: 700;
    margin-top: 4px;
  }
  .btn-primary:hover { filter: brightness(1.1); }
  .btn-teal {
    width: 100%;
    background: linear-gradient(135deg, #10b981, #06b6d4);
    color: #041318;
    border: none;
    padding: 13px;
    font-size: 14px;
    font-weight: 700;
    margin-top: 4px;
  }
  .btn-teal:hover { filter: brightness(1.08); }
  .btn:disabled { opacity: 0.55; cursor: wait; }

  .mode-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  .pill-group {
    display: flex;
    gap: 4px;
    background: rgba(8, 13, 28, 0.72);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 3px;
  }
  .pill {
    border: none;
    background: transparent;
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 7px;
    cursor: pointer;
  }
  .pill.active { background: var(--accent); color: #fff; }

  .sub-glass {
    background: rgba(8, 13, 28, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 12px 14px;
    margin-bottom: 14px;
  }
  .cap-text { font-size: 12.5px; margin-bottom: 8px; color: var(--text); }
  .progress {
    height: 8px;
    border-radius: 99px;
    background: rgba(255, 255, 255, 0.08);
    overflow: hidden;
  }
  .progress-bar {
    height: 100%;
    width: 0%;
    background: var(--teal);
    transition: width 0.25s ease, background 0.25s ease;
  }
  .progress-bar.danger { background: var(--danger); }

  .seed-out {
    color: var(--teal) !important;
    font-weight: 700;
    font-size: 14px !important;
  }
  .status-msg {
    font-size: 12.5px;
    margin-top: 10px;
    padding: 10px 12px;
    border-radius: 12px;
    display: none;
  }
  .status-msg.ok { display: block; background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(16, 185, 129, 0.45); color: #a7f3d0; }
  .status-msg.err { display: block; background: rgba(244, 63, 94, 0.16); border: 1px solid rgba(244, 63, 94, 0.45); color: #fecdd3; }
  .hidden { display: none !important; }

  @media (max-width: 600px) {
    body {
      padding: 12px 10px 24px;
      align-items: flex-start;
    }
    .orb { filter: blur(85px); opacity: 0.45; }
    .orb-1, .orb-2, .orb-3, .orb-4 { width: 260px; height: 260px; }
    .app { gap: 10px; }
    .glass { border-radius: 16px; }
    .header {
      padding: 12px 14px;
      flex-wrap: wrap;
      gap: 10px;
    }
    .brand h1 { font-size: 17px; }
    .brand p { font-size: 11px; }
    .lang-btn { padding: 7px 11px; font-size: 12px; min-height: 34px; }
    .tabs { padding: 5px; border-radius: 14px; }
    .tab-btn { font-size: 13px; padding: 11px 8px; min-height: 44px; }
    .card { padding: 15px 14px; }
    .grid-2 { grid-template-columns: 1fr; gap: 10px; }
    .mode-header {
      flex-direction: column;
      align-items: stretch;
      gap: 8px;
    }
    .pill-group { width: 100%; display: grid; grid-template-columns: 1fr 1fr; }
    .pill { padding: 8px 6px; font-size: 12.5px; text-align: center; min-height: 36px; }
    input[type="text"], input[type="password"], textarea {
      font-size: 16px;
      padding: 11px 12px;
    }
    .btn {
      padding: 11px 12px;
      font-size: 13px;
      min-height: 44px;
    }
    .btn-primary, .btn-teal {
      padding: 14px;
      font-size: 14.5px;
      min-height: 48px;
    }
    .seed-row {
      flex-direction: column;
      align-items: stretch;
    }
    .seed-actions {
      display: grid;
      grid-template-columns: 1fr 1fr;
      width: 100%;
    }
    .seed-actions .btn { width: 100%; text-align: center; }
  }

  @media (max-width: 380px) {
    .header { flex-direction: column; align-items: stretch; }
    .lang-switch { justify-content: space-between; }
    .lang-btn { flex: 1; text-align: center; }
    .tab-btn { font-size: 12px; padding: 10px 6px; }
  }
</style>
</head>
<body>
  <div class="orb orb-1"></div>
  <div class="orb orb-2"></div>
  <div class="orb orb-3"></div>
  <div class="orb orb-4"></div>

  <div class="app">
    <div class="glass header">
      <div class="brand">
        <h1>STEGO VAULT</h1>
        <p id="subtitle">Drag &amp; Drop • zlib + AES-256 + LSB</p>
      </div>
      <div class="lang-switch">
        <button class="lang-btn active" data-lang="uk">UA</button>
        <button class="lang-btn" data-lang="ru">RU</button>
        <button class="lang-btn" data-lang="en">EN</button>
      </div>
    </div>

    <div class="glass tabs">
      <button class="tab-btn active-hide" id="tabHideBtn"></button>
      <button class="tab-btn" id="tabExtractBtn"></button>
    </div>

    <div class="glass card" id="dropCard">
      <!-- HIDE TAB -->
      <div id="hidePane">
        <div class="field">
          <label id="lblHideSrc"></label>
          <div class="row">
            <input type="text" id="hideImgName" readonly placeholder="—" />
            <input type="file" id="hideImgInput" accept=".png,.bmp,.jpg,.jpeg" class="hidden" />
            <button class="btn" id="btnHideImg"></button>
          </div>
        </div>

        <div class="field">
          <div class="mode-header">
            <label id="lblHideMode" style="margin:0"></label>
            <div class="pill-group">
              <button class="pill active" id="pillText"></button>
              <button class="pill" id="pillFile"></button>
            </div>
          </div>
          <div id="textModeBox">
            <textarea id="secretText"></textarea>
          </div>
          <div id="fileModeBox" class="hidden">
            <div class="row">
              <input type="text" id="secretFileName" readonly placeholder="—" />
              <input type="file" id="secretFileInput" class="hidden" />
              <button class="btn" id="btnSecretFile"></button>
            </div>
          </div>
        </div>

        <div class="sub-glass">
          <div class="cap-text" id="capText"></div>
          <div class="progress"><div class="progress-bar" id="capBar"></div></div>
        </div>

        <div class="grid-2 field">
          <div>
            <label id="lblHidePwd"></label>
            <input type="password" id="hidePwd" />
          </div>
          <div>
            <label id="lblHideSeed"></label>
            <input type="text" id="hideCustomSeed" />
          </div>
        </div>

        <button class="btn btn-primary" id="btnRunHide"></button>

        <div class="sub-glass" style="margin-top:14px; margin-bottom:0;">
          <label id="lblSeedStatus" style="font-size:12px; color:var(--muted); display:block; margin-bottom:6px;"></label>
          <div class="row seed-row">
            <input type="text" id="generatedSeed" class="seed-out" readonly value="—" />
            <div class="seed-actions">
              <button class="btn" id="btnCopySeed"></button>
              <button class="btn" id="btnSaveKey"></button>
            </div>
          </div>
        </div>
        <div class="status-msg" id="hideStatus"></div>
      </div>

      <!-- EXTRACT TAB -->
      <div id="extractPane" class="hidden">
        <div class="field">
          <label id="lblExtImg"></label>
          <div class="row">
            <input type="text" id="extImgName" readonly placeholder="—" />
            <input type="file" id="extImgInput" accept=".png,.bmp" class="hidden" />
            <button class="btn" id="btnExtImg"></button>
          </div>
        </div>

        <div class="field">
          <label id="lblExtSeed"></label>
          <div class="row">
            <input type="text" id="extSeed" />
            <input type="file" id="extKeyInput" accept=".key,.txt" class="hidden" />
            <button class="btn" id="btnExtKey"></button>
          </div>
        </div>

        <div class="field">
          <label id="lblExtPwd"></label>
          <input type="password" id="extPwd" />
        </div>

        <button class="btn btn-teal" id="btnRunExtract"></button>

        <div class="field" style="margin-top:14px; margin-bottom:0;">
          <label id="lblExtRes"></label>
          <textarea id="extractedText" readonly style="color:var(--teal); min-height:110px;"></textarea>
        </div>
        <div class="status-msg" id="extractStatus"></div>
      </div>
    </div>
  </div>

<script>
const TR = __TRANSLATIONS_JSON__;
let lang = "uk";
let activeTab = "hide";
let payloadMode = "text";
let hideImgFile = null;
let secretFile = null;
let extImgFile = null;

const $ = id => document.getElementById(id);

function applyLang() {
  const t = TR[lang];
  document.title = t.app_title;
  $("subtitle").textContent = t.subtitle;
  $("tabHideBtn").textContent = t.tab_hide;
  $("tabExtractBtn").textContent = t.tab_extract;
  $("lblHideSrc").textContent = t.hide_src_label;
  $("btnHideImg").textContent = t.btn_browse;
  $("lblHideMode").textContent = t.hide_mode_label;
  $("pillText").textContent = t.mode_text;
  $("pillFile").textContent = t.mode_file;
  $("btnSecretFile").textContent = t.btn_browse;
  $("lblHidePwd").textContent = t.hide_pwd_label;
  $("lblHideSeed").textContent = t.hide_seed_label;
  $("btnRunHide").textContent = t.btn_hide;
  $("lblSeedStatus").textContent = t.seed_label_default;
  $("btnCopySeed").textContent = t.btn_copy;
  $("btnSaveKey").textContent = t.btn_save_key;

  $("lblExtImg").textContent = t.ext_img_label;
  $("btnExtImg").textContent = t.btn_browse;
  $("lblExtSeed").textContent = t.ext_seed_label;
  $("btnExtKey").textContent = t.btn_from_key;
  $("lblExtPwd").textContent = t.ext_pwd_label;
  $("btnRunExtract").textContent = t.btn_extract;
  $("lblExtRes").textContent = t.ext_result_label;

  document.querySelectorAll(".lang-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.lang === lang);
  });
  if (!hideImgFile) $("capText").textContent = t.cap_default;
  else updateCapacity();
}

document.querySelectorAll(".lang-btn").forEach(btn => {
  btn.addEventListener("click", () => { lang = btn.dataset.lang; applyLang(); });
});

function switchTab(tab) {
  activeTab = tab;
  $("hidePane").classList.toggle("hidden", tab !== "hide");
  $("extractPane").classList.toggle("hidden", tab !== "extract");
  $("tabHideBtn").className = "tab-btn" + (tab === "hide" ? " active-hide" : "");
  $("tabExtractBtn").className = "tab-btn" + (tab === "extract" ? " active-extract" : "");
}
$("tabHideBtn").onclick = () => switchTab("hide");
$("tabExtractBtn").onclick = () => switchTab("extract");

function setMode(m) {
  payloadMode = m;
  $("pillText").classList.toggle("active", m === "text");
  $("pillFile").classList.toggle("active", m === "file");
  $("textModeBox").classList.toggle("hidden", m !== "text");
  $("fileModeBox").classList.toggle("hidden", m !== "file");
  updateCapacity();
}
$("pillText").onclick = () => setMode("text");
$("pillFile").onclick = () => setMode("file");

$("btnHideImg").onclick = () => $("hideImgInput").click();
$("hideImgInput").onchange = e => {
  if (e.target.files[0]) {
    hideImgFile = e.target.files[0];
    $("hideImgName").value = hideImgFile.name;
    updateCapacity();
  }
};
$("btnSecretFile").onclick = () => $("secretFileInput").click();
$("secretFileInput").onchange = e => {
  if (e.target.files[0]) {
    secretFile = e.target.files[0];
    $("secretFileName").value = secretFile.name;
    updateCapacity();
  }
};
$("secretText").addEventListener("input", updateCapacity);

$("btnExtImg").onclick = () => $("extImgInput").click();
$("extImgInput").onchange = e => {
  if (e.target.files[0]) {
    extImgFile = e.target.files[0];
    $("extImgName").value = extImgFile.name;
  }
};
$("btnExtKey").onclick = () => $("extKeyInput").click();
$("extKeyInput").onchange = async e => {
  if (e.target.files[0]) {
    $("extSeed").value = (await e.target.files[0].text()).trim();
  }
};

// Drag & Drop
const dropCard = $("dropCard");
["dragenter", "dragover"].forEach(ev => dropCard.addEventListener(ev, e => {
  e.preventDefault();
  dropCard.classList.add("drag-over");
}));
["dragleave", "drop"].forEach(ev => dropCard.addEventListener(ev, e => {
  e.preventDefault();
  dropCard.classList.remove("drag-over");
}));
dropCard.addEventListener("drop", async e => {
  const files = Array.from(e.dataTransfer.files || []);
  for (const f of files) {
    const ext = f.name.slice(f.name.lastIndexOf(".")).toLowerCase();
    if (activeTab === "hide") {
      if ([".png", ".bmp", ".jpg", ".jpeg"].includes(ext) && files.length === 1) {
        hideImgFile = f;
        $("hideImgName").value = f.name;
      } else {
        setMode("file");
        secretFile = f;
        $("secretFileName").value = f.name;
      }
      updateCapacity();
    } else {
      if ([".png", ".bmp"].includes(ext)) {
        extImgFile = f;
        $("extImgName").value = f.name;
      } else if ([".key", ".txt"].includes(ext)) {
        $("extSeed").value = (await f.text()).trim();
      }
    }
  }
});

function fileToBase64(file) {
  return new Promise((res, rej) => {
    const r = new FileReader();
    r.onload = () => res(r.result.split(",")[1]);
    r.onerror = rej;
    r.readAsDataURL(file);
  });
}

async function updateCapacity() {
  if (!hideImgFile) return;
  try {
    const imgB64 = await fileToBase64(hideImgFile);
    let payloadB64 = "";
    if (payloadMode === "text") {
      const txt = $("secretText").value;
      if (txt) payloadB64 = btoa(unescape(encodeURIComponent(txt)));
    } else if (secretFile) {
      payloadB64 = await fileToBase64(secretFile);
    }
    const resp = await fetch("/api/capacity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang, image_b64: imgB64, payload_b64: payloadB64 })
    });
    const data = await resp.json();
    if (data.error) throw new Error(data.error);
    $("capText").textContent = data.text;
    $("capBar").style.width = data.percent + "%";
    $("capBar").classList.toggle("danger", data.overflow);
  } catch (err) {
    $("capText").textContent = err.message;
  }
}

function showStatus(id, msg, ok) {
  const el = $(id);
  el.textContent = msg;
  el.className = "status-msg " + (ok ? "ok" : "err");
}

function downloadBase64(b64, filename, mime="application/octet-stream") {
  const a = document.createElement("a");
  a.href = `data:${mime};base64,${b64}`;
  a.download = filename;
  a.click();
}

$("btnRunHide").onclick = async () => {
  const t = TR[lang];
  const pwd = $("hidePwd").value.trim();
  if (!hideImgFile || !pwd) return showStatus("hideStatus", t.dlg_missing_hide_msg, false);
  let payloadB64 = "", vname = "secret_message.txt";
  if (payloadMode === "text") {
    const txt = $("secretText").value;
    if (!txt.trim()) return showStatus("hideStatus", t.dlg_empty_text_msg, false);
    payloadB64 = btoa(unescape(encodeURIComponent(txt)));
  } else {
    if (!secretFile) return showStatus("hideStatus", t.dlg_no_file_msg, false);
    payloadB64 = await fileToBase64(secretFile);
    vname = secretFile.name;
  }
  $("btnRunHide").disabled = true;
  $("btnRunHide").textContent = t.btn_hide_busy;
  try {
    const imgB64 = await fileToBase64(hideImgFile);
    const resp = await fetch("/api/hide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        lang,
        image_b64: imgB64,
        payload_b64: payloadB64,
        filename: vname,
        password: pwd,
        seed: $("hideCustomSeed").value.trim() || null
      })
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error");
    $("generatedSeed").value = data.seed;
    $("lblSeedStatus").textContent = t.seed_label_unsaved;
    $("lblSeedStatus").style.color = "var(--amber)";
    downloadBase64(data.stego_b64, "stego_container.png", "image/png");
    showStatus("hideStatus", `${t.dlg_done_title} ${data.comp_info}`, true);
  } catch (err) {
    showStatus("hideStatus", err.message, false);
  } finally {
    $("btnRunHide").disabled = false;
    $("btnRunHide").textContent = t.btn_hide;
  }
};

$("btnCopySeed").onclick = () => {
  const s = $("generatedSeed").value;
  if (!s || s === "—") return;
  navigator.clipboard.writeText(s);
  $("lblSeedStatus").textContent = TR[lang].seed_label_copied;
  $("lblSeedStatus").style.color = "var(--teal)";
};

$("btnSaveKey").onclick = () => {
  const s = $("generatedSeed").value;
  if (!s || s === "—") return;
  const blob = new Blob([s], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "stego_container.key";
  a.click();
  $("lblSeedStatus").textContent = TR[lang].seed_label_saved.replace("{name}", "stego_container.key");
  $("lblSeedStatus").style.color = "var(--teal)";
};

$("btnRunExtract").onclick = async () => {
  const t = TR[lang];
  const seed = $("extSeed").value.trim();
  const pwd = $("extPwd").value.trim();
  if (!extImgFile || !seed || !pwd) return showStatus("extractStatus", t.dlg_missing_ext_msg, false);
  $("btnRunExtract").disabled = true;
  $("btnRunExtract").textContent = t.btn_extract_busy;
  try {
    const imgB64 = await fileToBase64(extImgFile);
    const resp = await fetch("/api/extract", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lang, image_b64: imgB64, seed, password: pwd })
    });
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.error || "Error");
    if (data.text !== null) {
      $("extractedText").value = data.text;
    } else {
      $("extractedText").value = t.ext_binary_msg.replace("{name}", data.filename);
      downloadBase64(data.file_b64, data.filename);
    }
    showStatus("extractStatus", `${t.dlg_ext_done_title} (${data.filename})`, true);
  } catch (err) {
    showStatus("extractStatus", err.message, false);
  } finally {
    $("btnRunExtract").disabled = false;
    $("btnRunExtract").textContent = t.btn_extract;
  }
};

applyLang();
</script>
</body>
</html>
"""


class StegoHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            html = HTML_PAGE.replace(
                "__TRANSLATIONS_JSON__", json.dumps(TRANSLATIONS, ensure_ascii=False)
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception as e:
            return self._send_json({"error": str(e)}, 400)

        lang = data.get("lang", "uk")
        tr = TRANSLATIONS.get(lang, TRANSLATIONS["uk"])

        try:
            if self.path == "/api/capacity":
                img_bytes = base64.b64decode(data["image_b64"])
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    tmp.write(img_bytes)
                    tmp_path = tmp.name
                try:
                    cap = get_image_capacity(tmp_path)
                finally:
                    os.remove(tmp_path)

                max_bytes = cap["max_file_bytes"]
                payload_b64 = data.get("payload_b64", "")
                if not payload_b64:
                    return self._send_json({
                        "text": tr["cap_ready"].format(
                            res=cap["resolution"], kb=cap["max_file_kb"], bytes=max_bytes
                        ),
                        "percent": 0,
                        "overflow": False,
                    })
                raw_bytes = base64.b64decode(payload_b64)
                eff = min(len(raw_bytes), len(zlib.compress(raw_bytes, level=6)))
                pct = min(100.0, (eff / max(1, max_bytes)) * 100)
                eff_kb = round(eff / 1024, 2)
                overflow = eff > max_bytes
                txt = (
                    tr["cap_overflow"].format(eff_kb=eff_kb, max_kb=cap["max_file_kb"])
                    if overflow
                    else tr["cap_ok"].format(
                        eff_kb=eff_kb, eff_b=eff, max_kb=cap["max_file_kb"], pct=pct
                    )
                )
                return self._send_json({"text": txt, "percent": round(pct, 1), "overflow": overflow})

            elif self.path == "/api/hide":
                img_bytes = base64.b64decode(data["image_b64"])
                raw_bytes = base64.b64decode(data["payload_b64"])
                with tempfile.TemporaryDirectory() as tmpdir:
                    src = os.path.join(tmpdir, "src.png")
                    out = os.path.join(tmpdir, "stego.png")
                    Image.open(io.BytesIO(img_bytes)).save(src)
                    used_seed, stats = hide_payload_in_image(
                        src, raw_bytes, data["filename"], out, data["password"], data.get("seed"), tr=tr
                    )
                    with open(out, "rb") as f:
                        stego_b64 = base64.b64encode(f.read()).decode("ascii")
                comp_info = (
                    tr["comp_yes"].format(
                        orig=stats["original_size"],
                        packed=stats["packed_size"],
                        ratio=stats["ratio_percent"],
                    )
                    if stats["is_compressed"]
                    else tr["comp_no"].format(orig=stats["original_size"])
                )
                return self._send_json({
                    "seed": used_seed,
                    "stego_b64": stego_b64,
                    "comp_info": comp_info,
                })

            elif self.path == "/api/extract":
                img_bytes = base64.b64decode(data["image_b64"])
                with tempfile.TemporaryDirectory() as tmpdir:
                    stego = os.path.join(tmpdir, "stego.png")
                    with open(stego, "wb") as f:
                        f.write(img_bytes)
                    restored_path, decoded_text = extract_payload_from_image(
                        stego, data["seed"], data["password"], tmpdir, tr=tr
                    )
                    with open(restored_path, "rb") as f:
                        file_b64 = base64.b64encode(f.read()).decode("ascii")
                    fname = os.path.basename(restored_path)
                return self._send_json({
                    "filename": fname,
                    "text": decoded_text,
                    "file_b64": file_b64,
                })

            self.send_error(404)
        except Exception as e:
            self._send_json({"error": str(e)}, 400)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), StegoHandler)
    print(f"Stego Vault Glassmorphism Host running at http://{HOST}:{PORT}", flush=True)
    server.serve_forever()
