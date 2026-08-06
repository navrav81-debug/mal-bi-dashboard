/* ============================================
   MAL ENTERPRISE BI — APPLICATION LOGIC
   ============================================ */

const D = DASHBOARD_DATA;
const months = D.monthly_trends.map(m => m.month);
const latest = D.monthly_trends[D.monthly_trends.length - 1];
const prev = D.monthly_trends[D.monthly_trends.length - 2];

// Chart defaults
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 11;
Chart.defaults.color = '#8b8fa3';
Chart.defaults.borderColor = '#2d3245';
Chart.defaults.plugins.legend.labels.boxWidth = 10;
Chart.defaults.plugins.legend.labels.boxHeight = 10;
Chart.defaults.plugins.legend.labels.padding = 12;

const COLORS = {
  accent: '#14b8a6',
  blue: '#3b82f6',
  purple: '#a855f7',
  orange: '#fb923c',
  success: '#22c55e',
  danger: '#ef4444',
  warning: '#f59e0b',
  muted: '#5a5e73'
};

// ============================================
// HELPERS
// ============================================
function fmtCurrency(n, compact = true) {
  if (n === 0 || n === null || n === undefined) return '$0';
  const abs = Math.abs(n);
  if (compact && abs >= 1e6) return '$' + (n / 1e6).toFixed(1) + 'M';
  if (compact && abs >= 1e3) return '$' + (n / 1e3).toFixed(1) + 'K';
  return '$' + Math.round(n).toLocaleString();
}

function fmtNumber(n) {
  if (n === null || n === undefined) return '—';
  return Math.round(n).toLocaleString();
}

function fmtPct(n) {
  return (n === null || n === undefined) ? '—' : n.toFixed(1) + '%';
}

function calcDelta(curr, prevVal, inverse = false) {
  if (!prevVal || prevVal === 0) return { val: '+0%', cls: 'flat', arrow: '—' };
  const pct = ((curr - prevVal) / prevVal * 100);
  const absPct = Math.abs(pct).toFixed(1);
  const isUp = pct > 0;
  const isGood = inverse ? !isUp : isUp;
  return {
    val: (isUp ? '↑ ' : '↓ ') + absPct + '%',
    cls: isGood ? 'up' : 'down',
    arrow: isUp ? '↑' : '↓'
  };
}

// ============================================
// NAVIGATION
// ============================================
document.querySelectorAll('.nav-item').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-item').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('view-' + btn.dataset.view).classList.add('active');
    window.scrollTo(0, 0);
  });
});

// ============================================
// EXECUTIVE DASHBOARD
// ============================================
function renderExecutive() {
  document.getElementById('latest-month-label').textContent = 'Latest: ' + latest.month;

  // KPI Cards
  const kpis = D.executive_kpis;
  
  // Active Customers
  const acDelta = calcDelta(kpis.active_customers, kpis.active_customers_prev);
  setKPI('kpi-ac-val', fmtNumber(kpis.active_customers), 'kpi-ac-delta', acDelta);
  
  // Approval Rate
  const arDelta = calcDelta(kpis.credit_approval_rate, kpis.credit_approval_rate_prev);
  setKPI('kpi-ar-val', fmtPct(kpis.credit_approval_rate), 'kpi-ar-delta', arDelta);
  
  // Gross Portfolio
  const gpDelta = calcDelta(kpis.gross_loan_portfolio, kpis.gross_loan_portfolio_prev);
  setKPI('kpi-gp-val', fmtCurrency(kpis.gross_loan_portfolio), 'kpi-gp-delta', gpDelta);
  
  // Net Revenue
  const nrDelta = calcDelta(kpis.net_revenue, kpis.net_revenue_prev);
  setKPI('kpi-nr-val', fmtCurrency(kpis.net_revenue), 'kpi-nr-delta', nrDelta);
  
  // Payment Volume
  const pvDelta = calcDelta(kpis.payment_volume, kpis.payment_volume_prev);
  setKPI('kpi-pv-val', fmtCurrency(kpis.payment_volume), 'kpi-pv-delta', pvDelta);
  
  // Savings AUM
  const saDelta = calcDelta(kpis.savings_aum, kpis.savings_aum_prev);
  setKPI('kpi-sa-val', fmtCurrency(kpis.savings_aum), 'kpi-sa-delta', saDelta);
  
  // NPL Ratio (inverse — lower is better)
  const nplDelta = calcDelta(kpis.npl_ratio, kpis.npl_ratio_prev, true);
  setKPI('kpi-npl-val', fmtPct(kpis.npl_ratio), 'kpi-npl-delta', nplDelta);
  
  // Payment Success Rate
  const psDelta = calcDelta(kpis.payment_success_rate, kpis.payment_success_rate_prev);
  setKPI('kpi-ps-val', fmtPct(kpis.payment_success_rate), 'kpi-ps-delta', psDelta);

  // Revenue Trend Chart
  new Chart(document.getElementById('chart-revenue-trend'), {
    type: 'bar',
    data: {
      labels: months,
      datasets: [
        { label: 'Interest Income', data: D.monthly_trends.map(m => m.interest_income), backgroundColor: COLORS.accent, borderRadius: 4 },
        { label: 'Fee Income', data: D.monthly_trends.map(m => m.fee_income), backgroundColor: COLORS.blue, borderRadius: 4 },
        { label: 'Losses', data: D.monthly_trends.map(m => -m.losses), backgroundColor: COLORS.danger, borderRadius: 4 }
      ]
    },
    options: chartOpts({ stacked: true, legend: true, yFmt: v => fmtCurrency(v) })
  });

  // Active Customers Comparison
  new Chart(document.getElementById('chart-active-comparison'), {
    type: 'bar',
    data: {
      labels: ['Product', 'Finance', 'Credit'],
      datasets: [{
        data: [latest.active_customers_product, latest.active_customers_finance, latest.active_customers_credit],
        backgroundColor: [COLORS.accent, COLORS.warning, COLORS.purple],
        borderRadius: 6,
        barThickness: 50
      }]
    },
    options: chartOpts({ legend: false, yFmt: v => fmtNumber(v), indexAxis: 'y' })
  });

  // Payment vs Savings
  new Chart(document.getElementById('chart-payment-savings'), {
    type: 'line',
    data: {
      labels: months,
      datasets: [
        { label: 'Payment Volume', data: D.monthly_trends.map(m => m.payment_volume), borderColor: COLORS.blue, backgroundColor: 'rgba(59,130,246,0.1)', tension: 0.3, fill: true },
        { label: 'Savings AUM', data: D.monthly_trends.map(m => m.savings_aum), borderColor: COLORS.accent, backgroundColor: 'rgba(20,184,166,0.1)', tension: 0.3, fill: true }
      ]
    },
    options: chartOpts({ legend: true, yFmt: v => fmtCurrency(v) })
  });

  // Portfolio Growth
  new Chart(document.getElementById('chart-portfolio-growth'), {
    type: 'line',
    data: {
      labels: months,
      datasets: [{
        label: 'Gross Loan Portfolio',
        data: D.monthly_trends.map(m => m.gross_loan_portfolio),
        borderColor: COLORS.purple,
        backgroundColor: 'rgba(168,85,247,0.1)',
        tension: 0.3,
        fill: true
      }]
    },
    options: chartOpts({ legend: false, yFmt: v => fmtCurrency(v) })
  });

  // Customer Growth
  new Chart(document.getElementById('chart-customer-growth'), {
    type: 'line',
    data: {
      labels: months,
      datasets: [
        { label: 'Total Customers', data: D.monthly_trends.map(m => m.total_customers), borderColor: COLORS.success, backgroundColor: 'rgba(34,197,94,0.1)', tension: 0.3, fill: true },
        { label: 'New Customers', data: D.monthly_trends.map(m => m.new_customers), borderColor: COLORS.orange, tension: 0.3, fill: false }
      ]
    },
    options: chartOpts({ legend: true, yFmt: v => fmtNumber(v) })
  });
}

function setKPI(valId, val, deltaId, delta) {
  document.getElementById(valId).textContent = val;
  const dEl = document.getElementById(deltaId);
  if (delta) {
    dEl.textContent = delta.val + ' vs prev month';
    dEl.className = 'kpi-delta ' + delta.cls;
  }
}

// ============================================
// CREDIT & LENDING DASHBOARD
// ============================================
function renderCredit() {
  // Funnel
  const funnel = D.credit_funnel;
  const funnelContainer = document.getElementById('funnel-container');
  const maxVal = funnel.Applied;
  const stages = [
    { label: 'Applied', val: funnel.Applied, cls: 'bar-1' },
    { label: 'Under Review', val: funnel['Under Review'], cls: 'bar-2' },
    { label: 'Approved', val: funnel.Approved, cls: 'bar-3' },
    { label: 'Disbursed', val: funnel.Disbursed, cls: 'bar-4' }
  ];
  
  funnelContainer.innerHTML = stages.map((s, i) => {
    const width = (s.val / maxVal * 100).toFixed(1);
    const conv = i > 0 ? ((s.val / stages[i-1].val) * 100).toFixed(1) + '% conv.' : '100% baseline';
    return `
      <div class="funnel-stage">
        <div class="funnel-label">${s.label}</div>
        <div class="funnel-bar-wrap">
          <div class="funnel-bar ${s.cls}" style="width: ${width}%">
            <span class="funnel-count">${fmtNumber(s.val)}</span>
            <span class="funnel-conv">${conv}</span>
          </div>
        </div>
      </div>
    `;
  }).join('');

  // KPI cards
  document.getElementById('kpi-disbursed-val').textContent = fmtCurrency(latest.total_disbursements);
  document.getElementById('kpi-ticket-val').textContent = fmtCurrency(latest.avg_ticket_size);
  document.getElementById('kpi-par30-val').textContent = fmtPct(latest.par30);
  document.getElementById('kpi-score-val').textContent = fmtNumber(D.avg_credit_score.approved);

  // Approval by Product
  const products = Object.keys(D.approval_by_product);
  new Chart(document.getElementById('chart-approval-product'), {
    type: 'bar',
    data: {
      labels: products,
      datasets: [{
        data: products.map(p => D.approval_by_product[p]),
        backgroundColor: [COLORS.accent, COLORS.blue, COLORS.purple],
        borderRadius: 6,
        barThickness: 40
      }]
    },
    options: chartOpts({ legend: false, yFmt: v => v.toFixed(0) + '%', yMax: 100 })
  });

  // Portfolio by Product
  new Chart(document.getElementById('chart-portfolio-product'), {
    type: 'doughnut',
    data: {
      labels: Object.keys(D.portfolio_by_product),
      datasets: [{
        data: Object.values(D.portfolio_by_product),
        backgroundColor: [COLORS.accent, COLORS.blue, COLORS.purple],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#8b8fa3', font: { size: 11 } } },
        tooltip: { callbacks: { label: ctx => ctx.label + ': ' + fmtCurrency(ctx.raw) } }
      }
    }
  });

  // Credit Score Comparison
  new Chart(document.getElementById('chart-credit-score'), {
    type: 'bar',
    data: {
      labels: ['Approved', 'Rejected'],
      datasets: [{
        data: [D.avg_credit_score.approved, D.avg_credit_score.rejected],
        backgroundColor: [COLORS.success, COLORS.danger],
        borderRadius: 6,
        barThickness: 50
      }]
    },
    options: chartOpts({ legend: false, yFmt: v => fmtNumber(v), yMax: 850 })
  });

  // DPD Distribution
  const dpd = D.dpd_distribution;
  new Chart(document.getElementById('chart-dpd'), {
    type: 'bar',
    data: {
      labels: dpd.labels,
      datasets: [
        {
          label: 'Loan Count',
          data: dpd.counts,
          backgroundColor: [COLORS.success, COLORS.warning, COLORS.orange, '#f97316', COLORS.danger],
          borderRadius: 6,
          yAxisID: 'y'
        },
        {
          label: 'Outstanding Balance',
          data: dpd.amounts,
          type: 'line',
          borderColor: COLORS.accent,
          backgroundColor: 'rgba(20,184,166,0.1)',
          tension: 0.3,
          yAxisID: 'y1'
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { labels: { color: '#8b8fa3' } } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#8b8fa3' } },
        y: { position: 'left', grid: { color: '#2d3245' }, ticks: { color: '#8b8fa3', callback: v => fmtNumber(v) } },
        y1: { position: 'right', grid: { display: false }, ticks: { color: '#8b8fa3', callback: v => fmtCurrency(v) } }
      }
    }
  });

  // Disbursement Trend
  new Chart(document.getElementById('chart-disbursement-trend'), {
    type: 'bar',
    data: {
      labels: months,
      datasets: [{
        label: 'Disbursement Volume',
        data: D.monthly_trends.map(m => m.total_disbursements),
        backgroundColor: COLORS.accent,
        borderRadius: 4
      }]
    },
    options: chartOpts({ legend: false, yFmt: v => fmtCurrency(v) })
  });
}

// ============================================
// METRIC CONFLICT RESOLUTION
// ============================================
function renderConflict() {
  const mc = D.metric_conflict;
  const grid = document.getElementById('conflict-grid');
  
  const defs = [
    { key: 'product', icon: '📊', color: COLORS.accent },
    { key: 'finance', icon: '💰', color: COLORS.warning },
    { key: 'credit', icon: '🏦', color: COLORS.purple }
  ];

  grid.innerHTML = defs.map(d => {
    const data = mc[d.key];
    const isCert = d.key === mc.certified.toLowerCase();
    return `
      <div class="conflict-card ${isCert ? 'certified' : ''}">
        ${isCert ? '<span class="certified-banner">✓ Certified Definition</span>' : ''}
        <div class="domain-tag">${data.owner}</div>
        <div class="conflict-count" style="color: ${d.color}">${fmtNumber(data.count)}</div>
        <div class="conflict-def">${data.definition}</div>
        <span class="conflict-status ${data.status.toLowerCase()}">${data.status}</span>
      </div>
    `;
  }).join('');

  // Reconciliation
  document.getElementById('conflict-reconciliation').innerHTML = `
    <div class="recon-header">
      <div class="recon-icon">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
      </div>
      <h3>Reconciled Definition</h3>
      <span class="recon-tag">Certified: ${mc.certified}</span>
    </div>
    <div class="recon-body">
      <p>${mc.rationale}</p>
      <br>
      <p><strong>Certified formula:</strong> COUNT DISTINCT(customer_id) WHERE txn_status = 'success' AND txn_date within last 30 days</p>
      <br>
      <p><strong>Current count (${latest.month}):</strong> ${fmtNumber(mc.product.count)} active customers</p>
      <p><strong>Finance definition count:</strong> ${fmtNumber(mc.finance.count)} — ${((mc.finance.count / mc.product.count) * 100).toFixed(1)}% of certified</p>
      <p><strong>Credit definition count:</strong> ${fmtNumber(mc.credit.count)} — ${((mc.credit.count / mc.product.count) * 100).toFixed(1)}% of certified</p>
    </div>
  `;

  // Trend chart
  new Chart(document.getElementById('chart-conflict-trend'), {
    type: 'line',
    data: {
      labels: months,
      datasets: [
        { label: 'Product (Certified)', data: D.monthly_trends.map(m => m.active_customers_product), borderColor: COLORS.accent, backgroundColor: 'rgba(20,184,166,0.1)', tension: 0.3, fill: true, borderWidth: 3 },
        { label: 'Finance', data: D.monthly_trends.map(m => m.active_customers_finance), borderColor: COLORS.warning, tension: 0.3, fill: false, borderDash: [5, 5] },
        { label: 'Credit', data: D.monthly_trends.map(m => m.active_customers_credit), borderColor: COLORS.purple, tension: 0.3, fill: false, borderDash: [5, 5] }
      ]
    },
    options: chartOpts({ legend: true, yFmt: v => fmtNumber(v) })
  });
}

// ============================================
// KPI DICTIONARY
// ============================================
function renderDictionary() {
  const table = document.getElementById('kpi-table');
  const headers = ['Metric ID', 'Metric Name', 'Domain Owner', 'Business Definition', 'Formula', 'Data Source', 'Refresh', 'Status'];
  const keys = ['metric_id', 'metric_name', 'domain_owner', 'business_definition', 'formula', 'data_source', 'refresh_cadence', 'status'];

  let html = '<thead><tr>';
  headers.forEach(h => html += `<th>${h}</th>`);
  html += '</tr></thead><tbody id="kpi-tbody"></tbody>';
  table.innerHTML = html;

  renderDictRows(D.kpi_dictionary);

  // Search
  document.getElementById('kpi-search').addEventListener('input', (e) => {
    const q = e.target.value.toLowerCase();
    const filtered = D.kpi_dictionary.filter(k =>
      k.metric_name.toLowerCase().includes(q) ||
      k.business_definition.toLowerCase().includes(q) ||
      k.domain_owner.toLowerCase().includes(q)
    );
    renderDictRows(filtered);
  });

  // Filter chips
  document.querySelectorAll('.filter-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      const filter = chip.dataset.filter;
      let filtered = D.kpi_dictionary;
      if (filter !== 'all') {
        filtered = D.kpi_dictionary.filter(k =>
          k.status === filter || k.domain_owner.includes(filter)
        );
      }
      renderDictRows(filtered);
    });
  });
}

function renderDictRows(rows) {
  const tbody = document.getElementById('kpi-tbody');
  if (!tbody) return;
  tbody.innerHTML = rows.map(k => {
    const statusCls = k.status === 'Certified' ? 'certified' : 'exploratory';
    return `<tr>
      <td class="metric-id-cell">${k.metric_id}</td>
      <td class="metric-name-cell">${k.metric_name}</td>
      <td>${k.domain_owner}</td>
      <td>${k.business_definition}</td>
      <td class="formula-cell">${k.formula}</td>
      <td>${k.data_source}</td>
      <td>${k.refresh_cadence}</td>
      <td class="status-cell"><span class="status-badge ${statusCls}">${k.status}</span></td>
    </tr>`;
  }).join('');
}

// ============================================
// SELF-SERVICE PORTAL
// ============================================
function renderSelfService() {
  // Datasets
  const grid = document.getElementById('dataset-grid');
  grid.innerHTML = D.datasets.map(ds => `
    <div class="dataset-card">
      <div class="dataset-name">${ds.name}</div>
      <div class="dataset-desc">${ds.description}</div>
      <div class="dataset-meta">
        <div class="dataset-meta-row"><span class="dataset-meta-label">Owner</span><span class="dataset-meta-val">${ds.owner}</span></div>
        <div class="dataset-meta-row"><span class="dataset-meta-label">Rows</span><span class="dataset-meta-val">${fmtNumber(ds.row_count)}</span></div>
        <div class="dataset-meta-row"><span class="dataset-meta-label">Refresh</span><span class="dataset-meta-val">${ds.refresh}</span></div>
        <div class="dataset-meta-row"><span class="dataset-meta-label">Access</span><span class="dataset-meta-val">${ds.access}</span></div>
        <div class="dataset-meta-row"><span class="dataset-meta-label">Key Columns</span><span class="dataset-meta-val" style="font-family: var(--font-mono); font-size: 10px;">${ds.columns}</span></div>
      </div>
    </div>
  `).join('');

  // Access steps
  document.getElementById('access-steps').innerHTML = D.sla.request_access
    .split('. ')
    .filter(s => s.trim())
    .map(s => `<li>${s.trim()}.</li>`)
    .join('');

  // SLA list
  const slaData = [
    { priority: 'P1', text: 'Dashboard down or data pipeline failure', time: 'Response within 1 hour' },
    { priority: 'P2', text: 'Data incorrect or metric discrepancy', time: 'Resolution within 4 hours' },
    { priority: 'P3', text: 'New dashboard or enhancement request', time: 'Delivery within 2 business days' }
  ];
  
  document.getElementById('sla-list').innerHTML = slaData.map(s => `
    <div class="sla-item">
      <span class="sla-priority ${s.priority.toLowerCase()}">${s.priority}</span>
      <div class="sla-text"><strong>${s.text}</strong><br>${s.time}</div>
    </div>
  `).join('');
}

// ============================================
// CHART OPTIONS HELPER
// ============================================
function chartOpts(opts = {}) {
  const config = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: opts.legend ? {
        display: true,
        position: 'top',
        labels: { color: '#8b8fa3', font: { size: 11 }, boxWidth: 10, boxHeight: 10 }
      } : { display: false },
      tooltip: {
        backgroundColor: '#161a23',
        borderColor: '#2d3245',
        borderWidth: 1,
        titleColor: '#e4e6ed',
        bodyColor: '#8b8fa3',
        padding: 10,
        cornerRadius: 6,
        callbacks: opts.yFmt ? { label: ctx => ctx.dataset.label + ': ' + opts.yFmt(ctx.raw) } : {}
      }
    },
    scales: {
      x: {
        stacked: opts.stacked || false,
        grid: { display: false },
        ticks: { color: '#8b8fa3', font: { size: 10 } }
      },
      y: {
        stacked: opts.stacked || false,
        grid: { color: '#2d3245' },
        ticks: { color: '#8b8fa3', font: { size: 10 }, callback: v => opts.yFmt ? opts.yFmt(v) : v },
        ...(opts.yMax ? { max: opts.yMax } : {})
      }
    }
  };
  
  if (opts.indexAxis === 'y') {
    config.indexAxis = 'y';
    config.scales = {
      y: { grid: { display: false }, ticks: { color: '#8b8fa3', font: { size: 11 } } },
      x: { grid: { color: '#2d3245' }, ticks: { color: '#8b8fa3', callback: v => opts.yFmt ? opts.yFmt(v) : v } }
    };
  }
  
  return config;
}

// ============================================
// INIT
// ============================================
renderExecutive();
renderCredit();
renderConflict();
renderDictionary();
renderSelfService();
