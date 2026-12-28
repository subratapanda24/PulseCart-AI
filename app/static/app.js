let dashboardData = null;
let currentFilter = 'all';

const COLORS = {
  Positive: '#10b981',
  Negative: '#ef4444',
  Sarcastic: '#8b5cf6',
  Mixed: '#f59e0b',
  Neutral: '#9ca3af',
};

function showToast(title, sub) {
  const toast = document.getElementById('toast');
  document.getElementById('toastTitle').textContent = title;
  document.getElementById('toastSub').textContent = sub;
  toast.classList.remove('hidden');
  setTimeout(() => toast.classList.add('hidden'), 3000);
}

function switchView(viewName) {
  document.querySelectorAll('.view-section').forEach((s) => s.classList.remove('active'));
  document.getElementById(`view-${viewName}`).classList.add('active');
  document.querySelectorAll('.nav-tab[data-view]').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === viewName);
  });
}

function openModal(item) {
  document.getElementById('modalTitle').textContent = `${item.id} · ${item.product_or_service}`;
  const recs = (item.recommendations || []).map((r) => `<li>${r}</li>`).join('');
  document.getElementById('modalBody').innerHTML = `
    <div class="q-meta">${item.customer_category} · ${item.date} · Rating ${item.rating}/5</div>
    <div><span class="badge badge-${item.sentiment}">${item.sentiment}</span> <span class="q-meta">(${Math.round((item.confidence || 0.9) * 100)}% confidence${item.rating_mismatch ? ', rating mismatch' : ''})</span></div>
    <div class="compare-cell">"${item.feedback_text}"</div>
    <div><strong>Reasoning:</strong> ${item.reasoning || 'N/A'}</div>
    <div><strong>Category:</strong> ${item.complaint_category} · <strong>Severity:</strong> ${item.severity}</div>
    <div><strong>Recommendations (${item.owner_team || 'CX'}):</strong><ul style="padding-left:18px;margin-top:4px;">${recs}</ul></div>
    <div class="q-meta">Pipeline: ${item.analysis_mode || 'gemini'}</div>
  `;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function fetchDashboard() {
  const res = await fetch('/api/feedback');
  dashboardData = await res.json();
  renderOverview();
  renderQueue();
}

function renderOverview() {
  const { kpis, breakdowns, items, config } = dashboardData;
  document.getElementById('kpiTotal').textContent = kpis.total_feedback;
  document.getElementById('kpiScore').textContent = kpis.sentiment_score;
  document.getElementById('kpiRating').textContent = kpis.avg_rating;
  document.getElementById('kpiMismatch').textContent = kpis.mismatch_count;
  document.getElementById('kpiFollowup').textContent = kpis.needs_followup;
  document.getElementById('kpiResolved').textContent = kpis.resolved_count;

  const badge = document.getElementById('geminiModeBadge');
  const modeText = document.getElementById('geminiModeText');
  if (config.gemini_configured) {
    badge.classList.add('live');
    modeText.textContent = 'Gemini Live';
  } else {
    badge.classList.remove('live');
    modeText.textContent = 'Demo Mode';
  }
  document.getElementById('n8nUrlDisplay').textContent = config.n8n_webhook_url;

  const total = Math.max(kpis.total_feedback, 1);
  const r = 46;
  const circ = 2 * Math.PI * r;
  let offset = 0;
  const segs = Object.entries(breakdowns.sentiments)
    .filter(([, c]) => c > 0)
    .map(([name, c]) => {
      const len = (c / total) * circ;
      const circle = `<circle cx="62" cy="62" r="${r}" fill="none" stroke="${COLORS[name]}" stroke-width="16" stroke-dasharray="${len} ${circ - len}" stroke-dashoffset="${-offset}" transform="rotate(-90 62 62)" />`;
      offset += len;
      return circle;
    })
    .join('');

  document.getElementById('sentimentDonut').innerHTML = `
    <svg width="124" height="124" viewBox="0 0 124 124">
      <circle cx="62" cy="62" r="${r}" fill="none" stroke="#f1f5f9" stroke-width="16" />
      ${segs}
    </svg>
    <div class="donut-center"><strong>${kpis.total_feedback}</strong><span>Total</span></div>
  `;

  document.getElementById('sentimentDistList').innerHTML = Object.entries(breakdowns.sentiments)
    .map(([name, c]) => `
      <div class="dist-row">
        <span class="dist-left"><span class="dist-swatch" style="background:${COLORS[name]};"></span>${name}</span>
        <span>${c} <span class="q-meta">(${Math.round((c / total) * 100)}%)</span></span>
      </div>
    `)
    .join('');

  const topComplaints = Object.entries(breakdowns.complaints).slice(0, 5);
  const maxC = Math.max(...topComplaints.map(([, c]) => c), 1);
  document.getElementById('complaintBarList').innerHTML = topComplaints
    .map(([cat, count]) => `
      <div>
        <div class="bar-row-head"><span>${cat}</span><span>${count}</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:${Math.round((count / maxC) * 100)}%"></div></div>
      </div>
    `)
    .join('');

  const tbody = document.getElementById('recentTableBody');
  tbody.innerHTML = items
    .slice(0, 7)
    .map((it) => `
      <tr data-row-id="${it.id}">
        <td class="cell-id">${it.id}</td>
        <td><strong>${it.product_or_service}</strong><div class="q-meta">${it.customer_category}<span class="channel-pill">${it.channel || it.source || 'Review'}</span></div></td>
        <td><div class="cell-truncate">${it.feedback_text}</div></td>
        <td><span class="badge badge-${it.sentiment}">${it.sentiment}</span></td>
        <td class="star-rating">★ ${it.rating}/5</td>
      </tr>
    `)
    .join('');

  tbody.querySelectorAll('tr').forEach((tr) => {
    tr.addEventListener('click', () => {
      const found = items.find((i) => i.id === tr.dataset.rowId);
      if (found) openModal(found);
    });
  });

  const recList = document.getElementById('priorityRecList');
  if (recList) {
    const openRecs = items.filter((i) => !i.resolved && i.recommendations && i.recommendations.length).slice(0, 3);
    recList.innerHTML = openRecs.length
      ? openRecs.map((it) => `
          <div class="rec-item" data-rec-id="${it.id}">
            <div class="rec-owner">${it.owner_team || 'Customer Experience'} · ${it.id}</div>
            <div class="rec-text">${it.recommendations[0]}</div>
          </div>
        `).join('')
      : '<div class="empty-state">All open recommendations resolved.</div>';
    recList.querySelectorAll('.rec-item').forEach((el) => {
      el.addEventListener('click', () => {
        const found = items.find((i) => i.id === el.dataset.recId);
        if (found) openModal(found);
      });
    });
  }
}

function renderQueue() {
  const items = dashboardData.items;
  const search = (document.getElementById('queueSearch').value || '').toLowerCase();

  document.getElementById('countAll').textContent = items.length;
  document.getElementById('countPending').textContent = items.filter((i) => i.needs_followup && !i.resolved).length;
  document.getElementById('countEdge').textContent = items.filter((i) => i.sentiment === 'Sarcastic' || i.sentiment === 'Mixed').length;
  document.getElementById('countResolved').textContent = items.filter((i) => i.resolved).length;

  const filtered = items.filter((it) => {
    if (currentFilter === 'pending' && !(it.needs_followup && !it.resolved)) return false;
    if (currentFilter === 'edge' && !(it.sentiment === 'Sarcastic' || it.sentiment === 'Mixed')) return false;
    if (currentFilter === 'resolved' && !it.resolved) return false;
    if (search) {
      const hay = `${it.feedback_text} ${it.product_or_service} ${it.complaint_category} ${(it.issue_tags || []).join(' ')}`.toLowerCase();
      if (!hay.includes(search)) return false;
    }
    return true;
  });

  document.getElementById('queueCardGrid').innerHTML = filtered
    .map((it) => `
      <div class="q-card">
        <div class="q-top">
          <div>
            <div class="q-title">${it.product_or_service}</div>
            <div class="q-meta">${it.id} · ${it.customer_category} · ${it.date} · ${it.rating}/5</div>
          </div>
          <span class="badge badge-${it.sentiment}">${it.sentiment}</span>
        </div>
        <div class="q-text">${it.feedback_text}</div>
        <div class="q-meta">Category: ${it.complaint_category} · Owner: ${it.owner_team || 'CX'}</div>
        <div class="q-foot">
          <button class="btn-secondary" style="flex:1;" data-detail="${it.id}">Inspect</button>
          <button class="btn-primary" style="flex:1;${it.resolved ? 'background:#ecfdf5;color:#065f46;border-color:#a7f3d0;' : ''}" data-resolve="${it.id}">
            ${it.resolved ? 'Resolved' : 'Mark Resolved'}
          </button>
        </div>
      </div>
    `)
    .join('');

  document.querySelectorAll('[data-detail]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const found = dashboardData.items.find((i) => i.id === btn.dataset.detail);
      if (found) openModal(found);
    });
  });

  document.querySelectorAll('[data-resolve]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const res = await fetch(`/api/feedback/${btn.dataset.resolve}/resolve`, { method: 'POST' });
      const data = await res.json();
      if (data.ok) {
        showToast(data.item.resolved ? 'Marked resolved' : 'Re-opened', data.item.id);
        await fetchDashboard();
      }
    });
  });
}

async function submitFeedback(viaN8n) {
  const payload = {
    feedback_text: document.getElementById('fText').value,
    customer_category: document.getElementById('fCustomer').value,
    product_or_service: document.getElementById('fProduct').value,
    date: document.getElementById('fDate').value,
    rating: Number(document.getElementById('fRating').value),
    channel: document.getElementById('fChannel').value,
    via_n8n: viaN8n,
  };
  const box = document.getElementById('liveResultBox');
  box.innerHTML = 'Running 3-prompt pipeline...';

  const res = await fetch('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    box.innerHTML = `<strong>Error:</strong> ${data.error || 'Request failed'}`;
    return;
  }

  if (viaN8n) {
    box.innerHTML = `<strong>Sent to local n8n webhook</strong><pre style="margin-top:8px;white-space:pre-wrap;font-size:12px;">${JSON.stringify(data.n8n_response, null, 2)}</pre>`;
    showToast('Sent to n8n', 'Workflow triggered');
    setTimeout(fetchDashboard, 1200);
    return;
  }

  const it = data.item;
  box.innerHTML = `
    <div style="color:#111827;">
      <div><span class="badge badge-${it.sentiment}">${it.sentiment}</span> <span class="q-meta">${Math.round(it.confidence * 100)}% confidence</span></div>
      <div style="margin-top:8px;"><strong>Category:</strong> ${it.complaint_category} (${it.severity})</div>
      <div style="margin-top:4px;"><strong>Summary:</strong> ${it.issue_summary}</div>
      <div style="margin-top:4px;"><strong>Recommendations (${it.owner_team}):</strong> ${(it.recommendations || []).join(' | ')}</div>
      <div class="q-meta" style="margin-top:6px;">Mode: ${it.analysis_mode}</div>
    </div>
  `;
  showToast('Analysis complete', `Added ${it.id}`);
  await fetchDashboard();
}

async function runFiveTestCases() {
  const res = await fetch('/api/run-test-cases', { method: 'POST' });
  const data = await res.json();
  const bar = document.getElementById('testSummaryBar');
  bar.classList.remove('hidden');
  bar.textContent = `Verification: ${data.passed} / ${data.total} passed (${data.accuracy_pct}% accuracy)`;

  document.getElementById('testResultsGrid').innerHTML = data.results
    .map((tc) => `
      <div class="q-card">
        <div class="q-top">
          <div class="q-title">${tc.test_case_id}: ${tc.category}</div>
          <span class="badge ${tc.passed ? 'badge-Positive' : 'badge-Negative'}">${tc.passed ? 'PASS' : 'FAIL'}</span>
        </div>
        <div class="q-text">${tc.feedback_text}</div>
        <div class="q-meta">Expected: <strong>${tc.expected_sentiment}</strong> · Predicted: <strong>${tc.predicted_sentiment}</strong></div>
        <div class="q-meta">${tc.reasoning}</div>
      </div>
    `)
    .join('');
}

async function loadPrompts() {
  const res = await fetch('/api/prompts');
  const data = await res.json();
  document.getElementById('promptsContainer').innerHTML = data.prompts
    .map((p) => `
      <div class="panel">
        <h2>${p.name}</h2>
        <p class="panel-sub" style="margin-top:4px;">Sample: ${p.sample_input}</p>
        <div class="compare-grid">
          <div class="compare-cell">
            <strong>V1 Baseline</strong>
            <p style="margin-top:4px;">${p.v1_output}</p>
          </div>
          <div class="compare-cell" style="background:#ecfdf5;border-color:#a7f3d0;">
            <strong>V2 Structured</strong>
            <p style="margin-top:4px;">${p.v2_output}</p>
          </div>
        </div>
      </div>
    `)
    .join('');
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-view]').forEach((el) => {
    el.addEventListener('click', () => switchView(el.dataset.view));
  });
  document.querySelectorAll('[data-goto]').forEach((el) => {
    el.addEventListener('click', () => switchView(el.dataset.goto));
  });
  document.querySelectorAll('.seg-btn').forEach((tab) => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.seg-btn').forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');
      currentFilter = tab.dataset.filter;
      renderQueue();
    });
  });

  document.getElementById('queueSearch').addEventListener('input', renderQueue);
  document.getElementById('refreshBtn').addEventListener('click', fetchDashboard);
  document.getElementById('printReportBtn').addEventListener('click', () => window.print());
  document.getElementById('closeModalBtn').addEventListener('click', () => {
    document.getElementById('detailModal').classList.add('hidden');
  });
  document.getElementById('analyzeForm').addEventListener('submit', (e) => {
    e.preventDefault();
    submitFeedback(false);
  });
  document.getElementById('submitN8nBtn').addEventListener('click', () => submitFeedback(true));
  document.getElementById('runTestsBtn').addEventListener('click', runFiveTestCases);
  document.getElementById('resetDataBtn').addEventListener('click', async () => {
    await fetch('/api/reset', { method: 'POST' });
    showToast('Dataset reset', 'Restored 12 sample entries');
    fetchDashboard();
  });

  fetchDashboard();
  loadPrompts();
  setInterval(fetchDashboard, 15000);
});
