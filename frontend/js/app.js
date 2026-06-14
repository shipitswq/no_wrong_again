// ============================================
// 错题本 — Frontend App
// ============================================

const API_BASE = "/api";
const GRADE_LIST = ["一年级","二年级","三年级","四年级","五年级","六年级","七年级","八年级","九年级","高一","高二","高三"];
const SUBJECT_LIST = ["数学","语文","英语","物理","化学","生物","历史","地理","政治"];

let currentSubmissions = [];

// -------- DOM refs --------
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);

const uploadForm = $("#uploadForm");
const gradeSelect = $("#gradeSelect");
const subjectSelect = $("#subjectSelect");
const fileInput = $("#fileInput");
const dropZone = $(".drop-zone");
const submitBtn = $(".btn-primary");
const cardGrid = $("#cardGrid");
const filterGrade = $("#filterGrade");
const filterSubject = $("#filterSubject");
const filterCount = $(".filter-count");
const modalOverlay = $("#modalOverlay");
const modalBody = $("#modalBody");
const modalClose = $(".modal-close");
const statusDot = $(".status-dot");
const statusText = $(".status-text");

// -------- Init --------
async function init() {
  populateSelects();
  await loadSubmissions();
}

function populateSelects() {
  [gradeSelect, filterGrade].forEach((sel) => {
    sel.innerHTML = `<option value="">全部年级</option>`;
    GRADE_LIST.forEach((g) => {
      sel.innerHTML += `<option value="${g}">${g}</option>`;
    });
  });
  [subjectSelect, filterSubject].forEach((sel) => {
    sel.innerHTML = `<option value="">全部学科</option>`;
    SUBJECT_LIST.forEach((s) => {
      sel.innerHTML += `<option value="${s}">${s}</option>`;
    });
  });
}

// -------- Load & Render --------
async function loadSubmissions() {
  cardGrid.innerHTML = `<div class="loading"><div class="spinner"></div><p>加载中...</p></div>`;

  const grade = filterGrade.value;
  const subject = filterSubject.value;
  const params = new URLSearchParams();
  if (grade) params.set("grade", grade);
  if (subject) params.set("subject", subject);

  try {
    const res = await fetch(`${API_BASE}/submissions?${params}`);
    const data = await res.json();
    currentSubmissions = data.records || [];
    renderCards(currentSubmissions);
    updateStatus(true);
  } catch (err) {
    cardGrid.innerHTML = `<div class="empty-state"><p>❌ 加载失败，请确保后端已启动</p></div>`;
    updateStatus(false);
  }
}

function renderCards(records) {
  filterCount.textContent = `共 ${records.length} 条记录`;

  if (records.length === 0) {
    cardGrid.innerHTML = `<div class="empty-state">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 4v16m8-8H4"/></svg>
      <p>还没有错题记录。上传第一道题吧！</p>
    </div>`;
    return;
  }

  cardGrid.innerHTML = records.map((r) => `
    <div class="card" data-id="${r.id}">
      <img class="card-thumb" src="${API_BASE}/images/${r.id}" alt="${r.title}"
           onerror="this.src='data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 width=%22200%22 height=%22160%22><rect fill=%22%23f3f4f6%22 width=%22200%22 height=%22160%22/><text x=%2250%%22 y=%2250%%22 text-anchor=%22middle%22 dy=%22.3em%22 fill=%22%239ca3af%22 font-size=%2214%22>图片加载失败</text></svg>'">
      <div class="card-body">
        <div class="card-title">${escapeHtml(r.title || "未命名")}</div>
        <div class="card-meta">${r.grade} · ${r.subject} · ${r.date}</div>
        <span class="card-error-type">${escapeHtml(r.error_type || "未分类")}</span>
      </div>
    </div>
  `).join("");

  // Click handlers
  $$(".card").forEach((el) => {
    el.addEventListener("click", () => openDetail(el.dataset.id));
  });
}

// -------- Upload --------
uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const grade = gradeSelect.value;
  const subject = subjectSelect.value;
  const file = fileInput.files[0];

  if (!grade || !subject) {
    showToast("请选择年级和学科", "error");
    return;
  }
  if (!file) {
    showToast("请选择错题图片", "error");
    return;
  }

  submitBtn.disabled = true;
  submitBtn.textContent = "提交中...";

  const formData = new FormData();
  formData.append("grade", grade);
  formData.append("subject", subject);
  formData.append("image", file);

  try {
    const res = await fetch(`${API_BASE}/submissions`, {
      method: "POST",
      body: formData,
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "提交失败");
    }

    showToast("✓ 错题已收录", "success");

    // Reset form
    uploadForm.reset();
    dropZone.classList.remove("has-file");
    dropZone.querySelector(".file-name").textContent = "";

    // Reload
    await loadSubmissions();
    if (data.submission) {
      openDetail(data.submission.id);
    }
  } catch (err) {
    showToast("✗ " + err.message, "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "提交错题";
  }
});

// -------- Drag & Drop --------
dropZone.addEventListener("click", () => fileInput.click());

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("dragover");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("dragover");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  if (e.dataTransfer.files.length) {
    fileInput.files = e.dataTransfer.files;
    handleFileSelected(e.dataTransfer.files[0]);
  }
});

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    handleFileSelected(fileInput.files[0]);
  }
});

function handleFileSelected(file) {
  const fn = dropZone.querySelector(".file-name");
  fn.textContent = `📄 ${file.name} (${(file.size / 1024).toFixed(0)} KB)`;
  dropZone.classList.add("has-file");
}

// -------- Detail Modal --------
async function openDetail(id) {
  modalBody.innerHTML = `<div class="loading"><div class="spinner"></div></div>`;
  modalOverlay.style.display = "flex";

  try {
    const res = await fetch(`${API_BASE}/submissions/${id}`);
    if (!res.ok) throw new Error("加载失败");
    const d = await res.json();
    renderDetail(d);
  } catch (err) {
    modalBody.innerHTML = `<p style="color:var(--danger);text-align:center;">加载失败：${err.message}</p>`;
  }
}

function renderDetail(d) {
  const et = (d.error_analysis && d.error_analysis.error_type) || "";
  let etClass = "";
  if (et.includes("概念")) etClass = "confusion";
  else if (et.includes("计算")) etClass = "calc";
  else if (et.includes("审题")) etClass = "reading";
  else if (et.includes("方法")) etClass = "method";

  const steps = (d.solution_approach && d.solution_approach.steps) || [];
  const keyPoints = (d.solution_approach && d.solution_approach.key_points) || [];
  const answer = (d.solution_approach && d.solution_approach.answer) || "";
  const similarQ = (d.similar_problem && d.similar_problem.question) || "";
  const similarA = (d.similar_problem && d.similar_problem.answer) || "";
  const extracted = d.extracted_problem || "";

  modalBody.innerHTML = `
    <div class="modal-image">
      <img src="${API_BASE}/images/${d.id}" alt="错题图片" style="max-width:100%;max-height:300px;border-radius:4px;border:1px solid var(--border);">
    </div>

    <div class="detail-section">
      <h3 class="green">原题（AI 提取）</h3>
      <p>${markdownTableToHtml(extracted).replace(/\n/g, "<br>") || '<span style="color:#999">暂未提取</span>'}</p>
    </div>

    <div class="detail-section">
      <h3 class="red">错题分析</h3>
      ${et ? `<div class="error-badge ${etClass}">${escapeHtml(et)}</div>` : ""}
      ${d.error_analysis && d.error_analysis.detail ? `<p>${escapeHtml(d.error_analysis.detail)}</p>` : ""}
    </div>

    <div class="detail-section">
      <h3 class="orange">解题思路</h3>
      ${keyPoints.length ? `<div class="key-points">${keyPoints.map(kp => `<span class="key-point">${escapeHtml(kp)}</span>`).join("")}</div>` : ""}
      ${steps.length ? `<ol>${steps.map(s => `<li>${escapeHtml(s)}</li>`).join("")}</ol>` : ""}
      ${answer ? `<p style="margin-top:6px;font-weight:600;">答案：${escapeHtml(answer)}</p>` : ""}
    </div>

    <div class="detail-section">
      <h3 class="purple">同类练习</h3>
      <p>${escapeHtml(similarQ).replace(/\n/g, "<br>") || '<span style="color:#999">暂未生成</span>'}</p>
      ${similarA ? `<p style="margin-top:4px;color:var(--text-secondary);font-size:13px;">答案：${escapeHtml(similarA)}</p>` : ""}
    </div>
  `;

  // Set footer buttons
  const footer = document.querySelector(".modal-footer");
  footer.innerHTML = `
    <button class="btn btn-primary" onclick="window.open('${API_BASE}/print/${d.id}','_blank')">🖨️ 打印</button>
    <button class="btn btn-danger" onclick="deleteSubmission('${d.id}')">🗑️ 删除</button>
  `;
}

modalClose.addEventListener("click", () => {
  modalOverlay.style.display = "none";
});
modalOverlay.addEventListener("click", (e) => {
  if (e.target === modalOverlay) modalOverlay.style.display = "none";
});

// -------- Delete --------
async function deleteSubmission(id) {
  if (!confirm("确定要删除这道错题吗？")) return;

  try {
    const res = await fetch(`${API_BASE}/submissions/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error("删除失败");
    showToast("已删除", "success");
    modalOverlay.style.display = "none";
    await loadSubmissions();
  } catch (err) {
    showToast("✗ " + err.message, "error");
  }
}

// -------- Filters --------
filterGrade.addEventListener("change", loadSubmissions);
filterSubject.addEventListener("change", loadSubmissions);

// -------- Utilities --------


function markdownTableToHtml(text) {
  if (!text) return '';
  const lines = text.split('\n');
  const result = [];
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (line.trim().startsWith('|') && line.trim().endsWith('|')) {
      const tbl = [];
      while (i < lines.length && lines[i].trim().startsWith('|') && lines[i].trim().endsWith('|')) {
        tbl.push(lines[i]); i++;
      }
      if (!tbl.length) continue;
      
      function parseRow(r) {
        let cells = r.split('|').map(c => c.trim());
        if (cells[0] === '') cells = cells.slice(1);
        if (cells.length && cells[cells.length-1] === '') cells = cells.slice(0, -1);
        return cells;
      }
      
      let dataStart = 0;
      if (tbl.length >= 2 && tbl[1].includes('---')) { dataStart = 2; }
      else { dataStart = 1; }
      
      const headers = tbl.length ? parseRow(tbl[0]) : [];
      const rows = [];
      for (let j = dataStart; j < tbl.length; j++) {
        const cells = parseRow(tbl[j]);
        if (cells.length) rows.push(cells);
      }
      
      const maxCols = Math.max(headers.length, ...rows.map(r => r.length));
      while (headers.length < maxCols) headers.push('');
      rows.forEach(r => { while (r.length < maxCols) r.push(''); });
      
      function esc(c) { return String(c).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'<br>'); }
      
      let html = '<div class="table-wrap"><table>';
      if (headers.length) {
        html += '<thead><tr>' + headers.map(h => '<th>' + esc(h) + '</th>').join('') + '</tr></thead>';
      }
      if (rows.length) {
        html += '<tbody>';
        rows.forEach(r => { html += '<tr>' + r.map(c => '<td>' + esc(c) + '</td>').join('') + '</tr>'; });
        html += '</tbody>';
      }
      html += '</table></div>';
      result.push(html);
    } else {
      result.push(line);
      i++;
    }
  }
  return result.join('\n');
}

function escapeHtml(str) {
  if (!str) return "";
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function showToast(msg, type) {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();

  const t = document.createElement("div");
  t.className = `toast ${type}`;
  t.textContent = msg;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3000);
}

function updateStatus(online) {
  statusDot.className = `status-dot ${online ? "online" : "offline"}`;
  statusText.textContent = online ? "已连接" : "未连接";
}

// -------- Start --------
document.addEventListener("DOMContentLoaded", init);
