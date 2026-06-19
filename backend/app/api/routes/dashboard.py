from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["dashboard"])

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_app():
    html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>INAI Intelligence</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root { --cream: #F8F3EA; --wine: #570228; --lilac: #B6A7CC; --gold: #C9A24B; --green: #4EE69A; --ink: #2A1620; --muted: #8A7480; }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { height: 100%; width: 100%; }
    body { font-family: 'Hanken Grotesk', sans-serif; background: linear-gradient(135deg, var(--cream) 0%, #FDFAF5 100%); color: var(--ink); }
    .app { display: grid; grid-template-columns: 280px 1fr; height: 100vh; }
    .sidebar { background: linear-gradient(180deg, #FFFFFF 0%, #FAF8F5 100%); padding: 28px 20px; overflow-y: auto; border-right: 1px solid rgba(87,2,40,0.08); }
    .brand { display: flex; align-items: center; gap: 12px; margin-bottom: 40px; font-family: 'Marcellus', serif; font-size: 24px; color: var(--wine); }
    .brand-icon { width: 56px; height: 56px; background: linear-gradient(135deg, var(--lilac) 0%, var(--wine) 100%); border-radius: 12px; display: flex; align-items: center; justify-content: center; animation: float 3s ease-in-out infinite; font-size: 32px; }
    @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
    .nav-item { padding: 14px 16px; margin: 8px 0; border-radius: 10px; cursor: pointer; transition: all 0.3s; border-left: 3px solid transparent; }
    .nav-item:hover { background: rgba(87,2,40,0.06); border-left-color: var(--wine); }
    .nav-item.active { background: rgba(87,2,40,0.1); border-left-color: var(--wine); color: var(--wine); font-weight: 600; }
    .main { overflow-y: auto; background: linear-gradient(135deg, var(--cream) 0%, #FDFAF5 100%); }
    .header { padding: 28px 32px; border-bottom: 1px solid rgba(87,2,40,0.08); background: #FFFFFF; }
    .header h1 { font-size: 28px; font-family: 'Marcellus', serif; color: var(--wine); margin-bottom: 8px; }
    .content { padding: 32px; }
    .view { display: none; }
    .view.active { display: block; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 24px; margin-bottom: 32px; }
    .card { background: #FFFFFF; border: 1px solid rgba(87,2,40,0.08); border-radius: 16px; padding: 24px; transition: all 0.3s; }
    .card:hover { transform: translateY(-4px); box-shadow: 0 12px 24px rgba(87,2,40,0.08); }
    .card-title { font-size: 14px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px; }
    .card-value { font-size: 32px; font-weight: 700; color: var(--wine); margin-bottom: 8px; }
    .card-subtitle { font-size: 13px; color: rgba(87,2,40,0.6); }
    .progress-bar { height: 8px; background: rgba(87,2,40,0.1); border-radius: 4px; overflow: hidden; margin-top: 12px; }
    .progress-fill { height: 100%; background: linear-gradient(90deg, var(--wine) 0%, var(--lilac) 100%); border-radius: 4px; }
    .flag { font-weight: 600; padding: 4px 8px; border-radius: 6px; font-size: 12px; }
    .flag-green { background: rgba(78,230,154,0.1); color: var(--green); }
    .flag-yellow { background: rgba(255,165,0,0.1); color: #FFA500; }
    .flag-red { background: rgba(255,107,107,0.1); color: #FF6B6B; }
    .table { width: 100%; border-collapse: collapse; margin-top: 16px; }
    .table th { background: rgba(87,2,40,0.05); padding: 12px 16px; text-align: left; font-weight: 600; font-size: 12px; color: var(--muted); }
    .table td { padding: 12px 16px; border-bottom: 1px solid rgba(87,2,40,0.05); }
    .table tr:hover { background: rgba(87,2,40,0.03); }
    .btn { padding: 10px 20px; border-radius: 8px; border: none; font-weight: 600; cursor: pointer; transition: all 0.3s; font-size: 13px; }
    .btn-primary { background: linear-gradient(135deg, var(--wine) 0%, var(--lilac) 100%); color: white; }
    .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 16px rgba(87,2,40,0.2); }
    .section { margin-bottom: 40px; }
    .section-title { font-size: 20px; font-family: 'Marcellus', serif; color: var(--wine); margin-bottom: 20px; }
    .alert { padding: 16px 20px; border-radius: 12px; margin-bottom: 16px; border-left: 4px solid; }
    .alert-warning { background: rgba(255,165,0,0.1); border-left-color: #FFA500; color: #FFA500; }
    .alert-critical { background: rgba(255,107,107,0.1); border-left-color: #FF6B6B; color: #FF6B6B; }
    .alert-info { background: rgba(182,167,204,0.1); border-left-color: var(--lilac); color: var(--lilac); }
  </style>
</head>
<body>
<div class="app">
  <div class="sidebar">
    <div class="brand">
      <div class="brand-icon">🐬</div>
      <span>INAI</span>
    </div>
    <nav>
      <div class="nav-item active" onclick="switchView('overview')">Overview</div>
      <div class="nav-item" onclick="switchView('credits')">Credits</div>
      <div class="nav-item" onclick="switchView('subscriptions')">Subscriptions</div>
      <div class="nav-item" onclick="switchView('reputation')">Reputation</div>
      <div class="nav-item" onclick="switchView('scans')">Scans</div>
      <div class="nav-item" onclick="switchView('admin')">Admin</div>
    </nav>
  </div>

  <div class="main">
    <div class="header">
      <h1 id="view-title">Overview</h1>
    </div>
    <div class="content" id="content"></div>
  </div>
</div>

<script>
const titles = {
  overview: 'Overview',
  credits: 'Credit Management',
  subscriptions: 'Subscriptions',
  reputation: 'Reputation Intelligence',
  scans: 'Scan History',
  admin: 'Admin Controls'
};

const views = {
  overview: `
    <div class="grid">
      <div class="card">
        <div class="card-title">Current Credits</div>
        <div class="card-value" id="credit-balance">250</div>
        <div class="progress-bar"><div class="progress-fill" style="width: 75%"></div></div>
        <div class="card-subtitle">75% of monthly allocation</div>
      </div>
      <div class="card">
        <div class="card-title">Active Subscription</div>
        <div class="card-value" style="color: var(--green);">Pro</div>
        <div class="card-subtitle">Renews in 12 days</div>
      </div>
      <div class="card">
        <div class="card-title">Total Scans</div>
        <div class="card-value">48</div>
        <div class="card-subtitle">12 basic, 36 advanced</div>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Recent Alerts</div>
      <div id="alerts-container"></div>
    </div>
  `,

  credits: `
    <div id="alerts-container"></div>
    <div class="grid">
      <div class="card">
        <div class="card-title">Available Credits</div>
        <div class="card-value">250</div>
        <div class="card-subtitle">from 300 monthly</div>
      </div>
      <div class="card">
        <div class="card-title">Total Used This Month</div>
        <div class="card-value">50</div>
        <div class="card-subtitle">Basic: 10 | Advanced: 40</div>
      </div>
      <div class="card">
        <div class="card-title">Credit Value</div>
        <div class="card-value">$50</div>
        <div class="card-subtitle">at $1 per credit</div>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Credit Transactions</div>
      <table class="table">
        <tr><th>Date</th><th>Type</th><th>Amount</th><th>Balance</th></tr>
        <tr><td>2026-06-19</td><td>Advanced Scan</td><td>-10</td><td>250</td></tr>
        <tr><td>2026-06-18</td><td>Subscription Renewal</td><td>+300</td><td>260</td></tr>
        <tr><td>2026-06-17</td><td>Basic Scan</td><td>-5</td><td>-40</td></tr>
      </table>
    </div>
  `,

  subscriptions: `
    <div class="section">
      <div class="section-title">Available Plans</div>
      <div class="grid">
        <div class="card">
          <div style="color: var(--wine); font-weight: 600; margin-bottom: 8px;">Starter</div>
          <div style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">100 credits/mo</div>
          <div style="font-size: 18px; margin-bottom: 16px;">$29/mo</div>
          <button class="btn btn-primary" onclick="alert('Upgrade to Starter')">Upgrade</button>
        </div>
        <div class="card" style="border-color: var(--wine);">
          <div style="color: var(--wine); font-weight: 600; margin-bottom: 8px;">Pro (Current)</div>
          <div style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">300 credits/mo</div>
          <div style="font-size: 18px; margin-bottom: 16px;">$79/mo</div>
          <button class="btn" style="background: #CCC; color: #666; cursor: not-allowed;">Current Plan</button>
        </div>
        <div class="card">
          <div style="color: var(--wine); font-weight: 600; margin-bottom: 8px;">Max</div>
          <div style="font-size: 24px; font-weight: 700; margin-bottom: 8px;">1000 credits/mo</div>
          <div style="font-size: 18px; margin-bottom: 16px;">$199/mo</div>
          <button class="btn btn-primary" onclick="alert('Upgrade to Max')">Upgrade</button>
        </div>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Current Subscription</div>
      <div class="card">
        <table class="table">
          <tr><th>Plan</th><td>Pro</td></tr>
          <tr><th>Credits/Month</th><td>300</td></tr>
          <tr><th>Price</th><td>$79/month</td></tr>
          <tr><th>Renewal Date</th><td>2026-07-01</td></tr>
          <tr><th>Auto-Renew</th><td>Enabled</td></tr>
        </table>
      </div>
    </div>
  `,

  reputation: `
    <div class="section">
      <div class="section-title">Reputation Assessment</div>
      <div class="grid">
        <div class="card">
          <div class="card-title">Reputation Score</div>
          <div class="card-value">82</div>
          <div class="progress-bar"><div class="progress-fill" style="width: 82%"></div></div>
          <div class="card-subtitle">Low Risk</div>
        </div>
        <div class="card">
          <div class="card-title">Investor Recommendation</div>
          <div style="font-size: 24px; margin-top: 8px;"><span class="flag flag-green">GREEN FLAG</span></div>
          <div class="card-subtitle">Safe to engage</div>
        </div>
        <div class="card">
          <div class="card-title">Risk Categories</div>
          <div style="margin-top: 12px; font-size: 13px;">
            <div>Legal: 0 issues</div>
            <div>Financial: 0 issues</div>
            <div>Governance: 0 issues</div>
            <div>Fraud: 0 issues</div>
          </div>
        </div>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Verified Risk Indicators</div>
      <div class="alert alert-info">No verified negative information found from public sources.</div>
      <table class="table">
        <tr><th>Category</th><th>Type</th><th>Source</th><th>Date</th></tr>
        <tr><td colspan="4" style="text-align: center; padding: 20px;">No risks detected</td></tr>
      </table>
    </div>
  `,

  scans: `
    <div class="section">
      <div class="section-title">Scan History</div>
      <table class="table">
        <tr><th>Date</th><th>Type</th><th>Credits</th><th>Data</th><th>Status</th></tr>
        <tr><td>2026-06-19</td><td>Advanced</td><td>10</td><td>Extracted</td><td><span class="flag flag-green">SUCCESS</span></td></tr>
        <tr><td>2026-06-18</td><td>Basic</td><td>5</td><td>Extracted</td><td><span class="flag flag-green">SUCCESS</span></td></tr>
        <tr><td>2026-06-17</td><td>Advanced</td><td>10</td><td>Enriched</td><td><span class="flag flag-green">SUCCESS</span></td></tr>
        <tr><td>2026-06-16</td><td>Basic</td><td>5</td><td>Extracted</td><td><span class="flag flag-green">SUCCESS</span></td></tr>
      </table>
    </div>
  `,

  admin: `
    <div class="section">
      <div class="section-title">Credit Configuration</div>
      <div class="card">
        <table class="table">
          <tr><th>Setting</th><th>Value</th><th>Action</th></tr>
          <tr><td>Basic Scan Cost</td><td>5 credits</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
          <tr><td>Advanced Scan Cost</td><td>10 credits</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
          <tr><td>Credit Expiry Days</td><td>365 days</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
          <tr><td>Fair Usage Limit</td><td>Unlimited</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
        </table>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Subscription Plans</div>
      <div class="card">
        <table class="table">
          <tr><th>Plan</th><th>Credits</th><th>Price</th><th>Users</th><th>Action</th></tr>
          <tr><td>Starter</td><td>100/mo</td><td>$29</td><td>5</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
          <tr><td>Pro</td><td>300/mo</td><td>$79</td><td>12</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
          <tr><td>Max</td><td>1000/mo</td><td>$199</td><td>3</td><td><button class="btn btn-primary" style="font-size: 11px;">Edit</button></td></tr>
        </table>
      </div>
    </div>
    <div class="section">
      <div class="section-title">Analytics</div>
      <div class="grid">
        <div class="card">
          <div class="card-title">Total Scans</div>
          <div class="card-value">1,247</div>
          <div class="card-subtitle">Basic: 312 | Advanced: 935</div>
        </div>
        <div class="card">
          <div class="card-title">Credits Consumed</div>
          <div class="card-value">10,620</div>
          <div class="card-subtitle">Average per scan: 8.5</div>
        </div>
        <div class="card">
          <div class="card-title">Revenue</div>
          <div class="card-value">$4,890</div>
          <div class="card-subtitle">From subscriptions</div>
        </div>
      </div>
    </div>
  `
};

function switchView(view) {
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  event.target.classList.add('active');
  document.getElementById('view-title').textContent = titles[view];
  document.getElementById('content').innerHTML = views[view];
  loadAlerts();
}

function loadAlerts() {
  const alerts = document.getElementById('alerts-container');
  if (!alerts) return;
  alerts.innerHTML = `
    <div class="alert alert-warning">You have 50 credits remaining - 17% of monthly allocation</div>
  `;
}

loadAlerts();
</script>
</body>
</html>"""
    return HTMLResponse(html)
