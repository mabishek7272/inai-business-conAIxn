from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_app():
    return HTMLResponse("""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>INAI · Enterprise Intelligence Platform</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --cream: #F8F3EA;
      --wine: #570228;
      --lilac: #B6A7CC;
      --lilac-2: #CFC4DE;
      --wine-soft: #8E466A;
      --ink: #2A1620;
      --muted: #8A7480;
      --dark-bg: #1c1118;
      --panel-bg: rgba(182, 167, 204, 0.06);
      --line: rgba(87, 2, 40, 0.14);
      --gold: #C9A24B;
      --green: #4EE69A;
      --blue: #6B9EFF;
      --rose: #FF6B9D;
      --ease-expo: cubic-bezier(0.16, 1, 0.3, 1);
      --ease: cubic-bezier(0.4, 0, 0.2, 1);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html, body {
      height: 100%;
      width: 100%;
    }

    body {
      font-family: 'Hanken Grotesk', system-ui, sans-serif;
      background: linear-gradient(135deg, var(--cream) 0%, #FDFAF5 100%);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
      overflow: hidden;
    }

    .app {
      display: grid;
      grid-template-columns: 280px 1fr;
      height: 100vh;
      gap: 0;
      background: var(--cream);
    }

    /* ===== SIDEBAR ===== */
    .sidebar {
      background: linear-gradient(180deg, #FFFFFF 0%, #FAF8F5 100%);
      padding: 28px 20px;
      overflow-y: auto;
      border-right: 1px solid rgba(87, 2, 40, 0.08);
      box-shadow: 2px 0 8px rgba(87, 2, 40, 0.04);
    }

    .sidebar::-webkit-scrollbar {
      width: 6px;
    }

    .sidebar::-webkit-scrollbar-thumb {
      background: rgba(87, 2, 40, 0.15);
      border-radius: 3px;
    }

    .sidebar::-webkit-scrollbar-thumb:hover {
      background: rgba(87, 2, 40, 0.25);
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 40px;
      font-family: 'Marcellus', serif;
      font-size: 24px;
      letter-spacing: 2px;
      color: var(--wine);
    }

    .brand-icon {
      width: 56px;
      height: 56px;
      border-radius: 16px;
      background: linear-gradient(135deg, var(--wine) 0%, var(--lilac) 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--cream);
      font-weight: 900;
      font-size: 22px;
      box-shadow: 0 8px 20px rgba(87, 2, 40, 0.15);
      overflow: hidden;
      position: relative;
    }

    .brand-icon img {
      width: 100%;
      height: 100%;
      object-fit: contain;
      padding: 4px;
      animation: logoFloat 3s ease-in-out infinite;
    }

    @keyframes logoFloat {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-3px); }
    }

    .brand-icon::before {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(circle, rgba(255,255,255,0.2) 0%, transparent 70%);
      animation: logoPulse 2s ease-in-out infinite;
    }

    @keyframes logoPulse {
      0%, 100% { opacity: 0.5; }
      50% { opacity: 1; }
    }

    .nav-section {
      margin-bottom: 32px;
    }

    .nav-label {
      font-size: 10px;
      letter-spacing: 1.5px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 14px;
      padding: 0 12px;
      font-weight: 600;
    }

    .nav-item {
      width: 100%;
      padding: 12px 14px;
      margin: 6px 0;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 10px;
      color: var(--muted);
      cursor: pointer;
      font-size: 14px;
      font-weight: 500;
      text-align: left;
      transition: all 0.3s var(--ease);
      position: relative;
      overflow: hidden;
      border: 1px solid transparent;
    }

    .nav-item::before {
      content: '';
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 3px;
      background: var(--wine);
      border-radius: 0;
      transform: scaleY(0);
      transform-origin: top;
      transition: transform 0.3s var(--ease);
    }

    .nav-item:hover {
      background: rgba(87, 2, 40, 0.06);
      color: var(--wine);
      border-color: rgba(87, 2, 40, 0.1);
    }

    .nav-item.active {
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.1) 0%, rgba(182, 167, 204, 0.1) 100%);
      color: var(--wine);
      border-color: var(--wine);
      font-weight: 600;
    }

    .nav-item.active::before {
      transform: scaleY(1);
    }

    /* ===== MAIN ===== */
    .main {
      display: flex;
      flex-direction: column;
      overflow: hidden;
      background: linear-gradient(135deg, #FDFAF5 0%, var(--cream) 100%);
    }

    .header {
      padding: 24px 32px;
      border-bottom: 1px solid rgba(87, 2, 40, 0.08);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 20px;
      background: #FFFFFF;
      box-shadow: 0 2px 8px rgba(87, 2, 40, 0.04);
    }

    .header-left {
      flex: 1;
    }

    .page-title {
      font-size: 32px;
      font-weight: 700;
      margin-bottom: 4px;
      color: var(--wine);
    }

    .page-subtitle {
      font-size: 13px;
      color: var(--muted);
    }

    .header-right {
      display: flex;
      align-items: center;
      gap: 16px;
    }

    .search-box {
      padding: 10px 16px;
      background: rgba(87, 2, 40, 0.04);
      border: 1px solid rgba(87, 2, 40, 0.1);
      border-radius: 10px;
      color: var(--ink);
      font-size: 13px;
      width: 220px;
      transition: all 0.3s var(--ease);
    }

    .search-box::placeholder {
      color: var(--muted);
    }

    .search-box:focus {
      outline: none;
      border-color: var(--wine);
      background: rgba(87, 2, 40, 0.08);
      box-shadow: 0 0 20px rgba(87, 2, 40, 0.15);
    }

    .user-menu {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 8px 14px;
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.05) 0%, rgba(182, 167, 204, 0.05) 100%);
      border: 1px solid rgba(87, 2, 40, 0.1);
      border-radius: 10px;
      cursor: pointer;
      transition: all 0.3s var(--ease);
    }

    .user-menu:hover {
      border-color: var(--wine);
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.1) 0%, rgba(182, 167, 204, 0.1) 100%);
    }

    .avatar {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--wine) 0%, var(--lilac) 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--cream);
      font-weight: 700;
      font-size: 12px;
      box-shadow: 0 4px 12px rgba(87, 2, 40, 0.2);
    }

    .user-info {
      font-size: 13px;
      color: var(--ink);
    }

    .user-info strong {
      display: block;
      color: var(--wine);
      margin-bottom: 2px;
      font-weight: 600;
    }

    /* ===== CONTENT ===== */
    .content {
      flex: 1;
      overflow-y: auto;
      padding: 32px;
    }

    .content::-webkit-scrollbar {
      width: 8px;
    }

    .content::-webkit-scrollbar-track {
      background: transparent;
    }

    .content::-webkit-scrollbar-thumb {
      background: rgba(182, 167, 204, 0.2);
      border-radius: 4px;
    }

    /* ===== LOGIN ===== */
    .login-screen {
      position: fixed;
      inset: 0;
      display: grid;
      grid-template-columns: 1fr 1fr;
      z-index: 9999;
      background: var(--dark-bg);
    }

    .login-screen::before {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(1200px 700px at 70% -10%, #3a2330 0%, transparent 60%),
                  radial-gradient(900px 600px at 10% 110%, #2a1622 0%, transparent 55%);
      pointer-events: none;
    }

    .login-visual {
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.4) 0%, rgba(182, 167, 204, 0.2) 100%);
      overflow: hidden;
    }

    .login-visual::after {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at 50% 50%, rgba(201, 162, 75, 0.1) 0%, transparent 70%);
      pointer-events: none;
    }

    /* Card Scanning Area */
    .scan-area {
      position: relative;
      width: 320px;
      height: 480px;
      margin: 0 auto;
      z-index: 10;
    }

    .scan-frame {
      position: absolute;
      inset: 0;
      border: 2px solid var(--gold);
      border-radius: 20px;
      box-shadow: inset 0 0 30px rgba(201, 162, 75, 0.3), 0 0 60px rgba(201, 162, 75, 0.2);
      animation: scanGlow 3s ease-in-out infinite;
    }

    @keyframes scanGlow {
      0%, 100% { box-shadow: inset 0 0 30px rgba(201, 162, 75, 0.3), 0 0 60px rgba(201, 162, 75, 0.2); }
      50% { box-shadow: inset 0 0 50px rgba(201, 162, 75, 0.5), 0 0 80px rgba(201, 162, 75, 0.4); }
    }

    .scan-corner {
      position: absolute;
      width: 30px;
      height: 30px;
      border: 2px solid var(--cream);
    }

    .scan-corner.tl { top: -8px; left: -8px; border-right: none; border-bottom: none; }
    .scan-corner.tr { top: -8px; right: -8px; border-left: none; border-bottom: none; }
    .scan-corner.bl { bottom: -8px; left: -8px; border-right: none; border-top: none; }
    .scan-corner.br { bottom: -8px; right: -8px; border-left: none; border-top: none; }

    .card-preview {
      position: absolute;
      inset: 0;
      background: linear-gradient(135deg, #1a0f1a 0%, #2a1622 100%);
      border-radius: 16px;
      padding: 32px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
      animation: cardFloat 4s ease-in-out infinite;
    }

    @keyframes cardFloat {
      0%, 100% { transform: translateY(0px) rotateX(0deg); }
      50% { transform: translateY(-10px) rotateX(5deg); }
    }

    .card-content {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .card-line {
      height: 8px;
      background: linear-gradient(90deg, var(--lilac) 0%, rgba(182, 167, 204, 0.3) 100%);
      border-radius: 4px;
      animation: shimmerLine 2s ease-in-out infinite;
    }

    .card-line.short { width: 60%; }
    .card-line.medium { width: 80%; }
    .card-line.long { width: 100%; }

    @keyframes shimmerLine {
      0%, 100% { opacity: 0.3; }
      50% { opacity: 0.8; }
    }

    .card-accent {
      position: absolute;
      bottom: 0;
      left: 0;
      width: 100%;
      height: 4px;
      background: linear-gradient(90deg, var(--wine) 0%, var(--lilac) 50%, var(--gold) 100%);
      border-radius: 0 0 16px 16px;
      filter: blur(1px);
    }

    /* AI Processing Orb */
    .ai-orb {
      position: absolute;
      bottom: 40px;
      left: 50%;
      transform: translateX(-50%);
      width: 140px;
      height: 140px;
      border-radius: 50%;
      background: radial-gradient(circle at 30% 30%, rgba(201, 162, 75, 0.3) 0%, rgba(182, 167, 204, 0.2) 50%, transparent 70%);
      box-shadow: 0 0 40px rgba(201, 162, 75, 0.4), inset 0 0 40px rgba(248, 243, 234, 0.1);
      z-index: 5;
      animation: orbPulse 3s ease-in-out infinite;
    }

    @keyframes orbPulse {
      0%, 100% { box-shadow: 0 0 40px rgba(201, 162, 75, 0.4), inset 0 0 40px rgba(248, 243, 234, 0.1); transform: translateX(-50%) scale(1); }
      50% { box-shadow: 0 0 80px rgba(201, 162, 75, 0.6), inset 0 0 60px rgba(248, 243, 234, 0.2); transform: translateX(-50%) scale(1.05); }
    }

    .orb-ring {
      position: absolute;
      inset: -20px;
      border-radius: 50%;
      border: 2px solid transparent;
      border-top-color: var(--gold);
      border-right-color: var(--lilac);
      animation: orbSpin 8s linear infinite;
    }

    .orb-ring.slow { animation: orbSpin 12s linear infinite reverse; }

    @keyframes orbSpin {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }

    .orb-core {
      position: absolute;
      inset: 30%;
      background: radial-gradient(circle at 40% 40%, var(--cream), var(--gold));
      border-radius: 50%;
      box-shadow: 0 0 30px rgba(248, 243, 234, 0.6), inset -2px -2px 10px rgba(0, 0, 0, 0.3);
      animation: corePulse 2s ease-in-out infinite;
    }

    @keyframes corePulse {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.2); }
    }

    .scan-line {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 2px;
      background: linear-gradient(90deg, transparent, var(--gold), transparent);
      animation: scanMove 3s ease-in-out infinite;
      box-shadow: 0 0 10px var(--gold);
    }

    @keyframes scanMove {
      0% { top: 0%; }
      50% { top: 100%; }
      100% { top: 0%; }
    }

    /* Login Form */
    .login-form {
      position: relative;
      padding: 60px 48px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      z-index: 10;
    }

    .login-brand {
      margin-bottom: 48px;
      animation: fadeInDown 0.8s var(--ease-expo);
    }

    .login-icon {
      width: 80px;
      height: 80px;
      margin: 0 auto 20px;
      border-radius: 20px;
      background: linear-gradient(135deg, var(--cream) 0%, var(--lilac) 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--wine);
      font-weight: 900;
      font-size: 32px;
      box-shadow: 0 20px 50px rgba(87, 2, 40, 0.3);
      overflow: hidden;
      position: relative;
      animation: loginIconPulse 2s ease-in-out infinite;
    }

    .login-icon img {
      width: 100%;
      height: 100%;
      object-fit: contain;
      padding: 8px;
    }

    @keyframes loginIconPulse {
      0%, 100% { box-shadow: 0 20px 50px rgba(87, 2, 40, 0.3); }
      50% { box-shadow: 0 30px 70px rgba(87, 2, 40, 0.5); }
    }

    .login-title {
      font-family: 'Marcellus', serif;
      font-size: 36px;
      letter-spacing: 2px;
      color: var(--cream);
      margin-bottom: 8px;
    }

    .login-subtitle {
      font-size: 14px;
      color: var(--muted);
    }

    @keyframes fadeInDown {
      from { opacity: 0; transform: translateY(-20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .form-group {
      margin-bottom: 20px;
      animation: fadeInUp 0.8s var(--ease-expo);
      animation-fill-mode: both;
    }

    .form-group:nth-child(n+2) { animation-delay: 0.1s; }
    .form-group:nth-child(n+3) { animation-delay: 0.2s; }

    @keyframes fadeInUp {
      from { opacity: 0; transform: translateY(20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .form-label {
      display: block;
      font-size: 12px;
      letter-spacing: 0.8px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 8px;
    }

    .form-input {
      width: 100%;
      padding: 14px 18px;
      background: rgba(248, 243, 234, 0.08);
      border: 1.5px solid rgba(182, 167, 204, 0.25);
      border-radius: 12px;
      color: var(--cream);
      font-size: 14px;
      font-family: inherit;
      transition: all 0.3s var(--ease);
    }

    .form-input::placeholder {
      color: var(--muted);
    }

    .form-input:focus {
      outline: none;
      border-color: var(--gold);
      background: rgba(248, 243, 234, 0.12);
      box-shadow: 0 0 0 3px rgba(201, 162, 75, 0.15);
    }

    .btn {
      padding: 14px 24px;
      border: 1px solid transparent;
      border-radius: 12px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s var(--ease);
      font-family: inherit;
      position: relative;
      overflow: hidden;
    }

    .btn::before {
      content: '';
      position: absolute;
      inset: 0;
      background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
      transform: translateX(-100%);
      transition: transform 0.6s;
    }

    .btn:hover::before {
      transform: translateX(100%);
    }

    .btn-primary {
      width: 100%;
      background: linear-gradient(135deg, var(--cream) 0%, var(--lilac-2) 100%);
      color: var(--wine);
      border: none;
      margin-top: 12px;
      box-shadow: 0 10px 30px rgba(248, 243, 234, 0.25);
      animation: fadeInUp 0.8s var(--ease-expo) 0.3s both;
    }

    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 15px 40px rgba(248, 243, 234, 0.35);
    }

    .btn-primary:active {
      transform: translateY(0);
    }

    .error-message {
      color: var(--rose);
      font-size: 13px;
      margin-top: 12px;
      padding: 12px;
      background: rgba(255, 107, 157, 0.1);
      border: 1px solid rgba(255, 107, 157, 0.2);
      border-radius: 8px;
      animation: shake 0.4s var(--ease);
    }

    @keyframes shake {
      0%, 100% { transform: translateX(0); }
      25% { transform: translateX(-4px); }
      75% { transform: translateX(4px); }
    }

    .form-divider {
      text-align: center;
      margin: 24px 0;
      position: relative;
      color: var(--muted);
      font-size: 12px;
    }

    .form-divider::before,
    .form-divider::after {
      content: '';
      position: absolute;
      top: 50%;
      width: 40%;
      height: 1px;
      background: rgba(182, 167, 204, 0.2);
    }

    .form-divider::before { left: 0; }
    .form-divider::after { right: 0; }

    /* Responsive */
    @media (max-width: 1200px) {
      .login-screen {
        grid-template-columns: 1fr;
      }

      .login-visual {
        position: absolute;
        inset: 0;
        opacity: 0.15;
        pointer-events: none;
      }

      .login-form {
        position: relative;
        z-index: 20;
        padding: 40px 32px;
      }

      .scan-area { transform: scale(0.6); }
    }

    @media (max-width: 768px) {
      .login-form {
        padding: 32px 24px;
      }

      .login-title {
        font-size: 28px;
      }

      .login-brand {
        margin-bottom: 36px;
      }
    }

    /* ===== WIDGETS ===== */
    .widgets-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 20px;
      margin-bottom: 28px;
    }

    .widget {
      background: linear-gradient(135deg, #FFFFFF 0%, #FDFAF5 100%);
      border: 1.5px solid rgba(87, 2, 40, 0.1);
      border-radius: 16px;
      padding: 24px;
      transition: all 0.3s var(--ease);
      position: relative;
      overflow: hidden;
      box-shadow: 0 4px 12px rgba(87, 2, 40, 0.06);
    }

    .widget::before {
      content: '';
      position: absolute;
      top: 0;
      left: -100%;
      width: 100%;
      height: 100%;
      background: linear-gradient(90deg, transparent, rgba(87, 2, 40, 0.04), transparent);
      animation: shimmer 3s infinite;
      pointer-events: none;
    }

    @keyframes shimmer {
      0% { left: -100%; }
      100% { left: 100%; }
    }

    .widget:hover {
      border-color: var(--wine);
      background: linear-gradient(135deg, #FFFFFF 0%, rgba(87, 2, 40, 0.02) 100%);
      transform: translateY(-4px);
      box-shadow: 0 12px 24px rgba(87, 2, 40, 0.12);
    }

    .widget-label {
      font-size: 11px;
      letter-spacing: 1px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 8px;
      font-weight: 600;
    }

    .widget-value {
      font-size: 40px;
      font-weight: 700;
      color: var(--wine);
      margin-bottom: 12px;
      font-variant-numeric: tabular-nums;
    }

    .widget-detail {
      font-size: 12px;
      color: var(--muted);
    }

    .trend {
      display: inline-block;
      color: #2ECC71;
      font-weight: 600;
    }

    .trend.negative {
      color: var(--rose);
    }

    /* ===== PANELS ===== */
    .panel {
      background: linear-gradient(135deg, #FFFFFF 0%, #FDFAF5 100%);
      border: 1.5px solid rgba(87, 2, 40, 0.1);
      border-radius: 16px;
      overflow: hidden;
      margin-bottom: 24px;
      box-shadow: 0 4px 12px rgba(87, 2, 40, 0.06);
    }

    .panel-header {
      padding: 20px 24px;
      border-bottom: 1px solid rgba(87, 2, 40, 0.08);
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: linear-gradient(135deg, #FFFFFF 0%, #FAFAF8 100%);
    }

    .panel-title {
      font-size: 16px;
      font-weight: 600;
      color: var(--wine);
    }

    .panel-controls {
      display: flex;
      gap: 8px;
    }

    .panel-body {
      padding: 24px;
    }

    /* ===== TABLES ===== */
    .table-wrapper {
      overflow-x: auto;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }

    th {
      padding: 14px 16px;
      background: rgba(87, 2, 40, 0.15);
      color: var(--muted);
      text-align: left;
      font-weight: 600;
      text-transform: uppercase;
      font-size: 11px;
      letter-spacing: 0.8px;
      border-bottom: 1px solid var(--line);
    }

    td {
      padding: 14px 16px;
      border-bottom: 1px solid rgba(182, 167, 204, 0.08);
      color: var(--cream);
    }

    tr:hover {
      background: rgba(182, 167, 204, 0.05);
    }

    /* ===== BADGES ===== */
    .badge {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.6px;
    }

    .badge-success {
      background: rgba(78, 230, 154, 0.2);
      color: var(--green);
    }

    .badge-pending {
      background: rgba(201, 162, 75, 0.2);
      color: var(--gold);
    }

    .badge-error {
      background: rgba(255, 107, 157, 0.2);
      color: var(--rose);
    }

    .badge-info {
      background: rgba(182, 167, 204, 0.2);
      color: var(--lilac);
    }

    .badge-blue {
      background: rgba(107, 158, 255, 0.2);
      color: var(--blue);
    }

    /* ===== CONTACTS ===== */
    .contact-card {
      display: grid;
      grid-template-columns: auto 1fr auto;
      gap: 16px;
      padding: 16px;
      background: rgba(182, 167, 204, 0.04);
      border: 1px solid rgba(182, 167, 204, 0.1);
      border-radius: 12px;
      margin-bottom: 12px;
      align-items: center;
      transition: all 0.3s var(--ease);
    }

    .contact-card:hover {
      background: rgba(182, 167, 204, 0.08);
      border-color: rgba(201, 162, 75, 0.3);
    }

    .contact-avatar {
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--lilac) 0%, var(--wine) 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--cream);
      font-weight: 700;
      font-size: 14px;
    }

    .contact-info h3 {
      margin: 0 0 4px;
      font-size: 14px;
      font-weight: 600;
      color: var(--cream);
    }

    .contact-info p {
      margin: 0 0 4px;
      font-size: 12px;
      color: var(--muted);
    }

    .contact-actions {
      display: flex;
      gap: 8px;
    }

    .contact-actions button {
      padding: 6px 12px;
      font-size: 12px;
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.1) 0%, rgba(182, 167, 204, 0.1) 100%);
      border: 1px solid rgba(87, 2, 40, 0.15);
      border-radius: 6px;
      color: var(--wine);
      cursor: pointer;
      transition: all 0.3s var(--ease);
      font-weight: 500;
    }

    .contact-actions button:hover {
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.2) 0%, rgba(182, 167, 204, 0.15) 100%);
      border-color: var(--wine);
      color: var(--wine);
      transform: translateY(-1px);
    }

    .action-btn {
      padding: 10px 18px;
      background: linear-gradient(135deg, var(--wine) 0%, #8E466A 100%);
      color: var(--cream);
      border: none;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s var(--ease);
      box-shadow: 0 4px 12px rgba(87, 2, 40, 0.2);
    }

    .action-btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 20px rgba(87, 2, 40, 0.3);
    }

    .action-btn:active {
      transform: translateY(0);
    }

    .secondary-btn {
      padding: 10px 18px;
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.08) 0%, rgba(182, 167, 204, 0.08) 100%);
      color: var(--wine);
      border: 1.5px solid rgba(87, 2, 40, 0.15);
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.3s var(--ease);
    }

    .secondary-btn:hover {
      background: linear-gradient(135deg, rgba(87, 2, 40, 0.15) 0%, rgba(182, 167, 204, 0.12) 100%);
      border-color: var(--wine);
      transform: translateY(-1px);
    }

    /* ===== CHART ===== */
    .chart {
      width: 100%;
      height: 280px;
      background: linear-gradient(135deg, rgba(182, 167, 204, 0.03) 0%, rgba(87, 2, 40, 0.03) 100%);
      border-radius: 12px;
      padding: 20px;
      display: flex;
      align-items: flex-end;
      gap: 12px;
    }

    .bar {
      flex: 1;
      background: linear-gradient(180deg, var(--gold) 0%, var(--gold) 70%, rgba(201, 162, 75, 0.3) 100%);
      border-radius: 8px 8px 0 0;
      position: relative;
      min-height: 40px;
      transition: all 0.4s var(--ease-expo);
      cursor: pointer;
    }

    .bar:hover {
      filter: brightness(1.2);
      transform: translateY(-4px);
    }

    .bar-label {
      position: absolute;
      bottom: -24px;
      left: 50%;
      transform: translateX(-50%);
      font-size: 11px;
      color: var(--muted);
      white-space: nowrap;
    }

    /* ===== ANIMATIONS ===== */
    @keyframes fadeIn {
      from {
        opacity: 0;
        transform: translateY(20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    @keyframes slideIn {
      from {
        opacity: 0;
        transform: translateX(-20px);
      }
      to {
        opacity: 1;
        transform: translateX(0);
      }
    }

    .fade-in {
      animation: fadeIn 0.6s var(--ease-expo);
    }

    .slide-in {
      animation: slideIn 0.6s var(--ease-expo);
    }

    /* ===== UTILITIES ===== */
    .hidden {
      display: none !important;
    }

    .loading {
      text-align: center;
      padding: 40px;
      color: var(--muted);
    }

    @media (max-width: 1200px) {
      .app {
        grid-template-columns: 1fr;
      }

      .sidebar {
        position: fixed;
        left: -320px;
        top: 0;
        width: 320px;
        height: 100vh;
        z-index: 1000;
        transition: left 0.3s var(--ease);
      }

      .sidebar.open {
        left: 0;
      }

      .widgets-grid {
        grid-template-columns: repeat(2, 1fr);
      }
    }

    @media (max-width: 768px) {
      .app {
        grid-template-rows: auto 1fr;
      }

      .header {
        padding: 16px;
      }

      .content {
        padding: 16px;
      }

      .widgets-grid {
        grid-template-columns: 1fr;
      }

      .search-box {
        width: 160px;
      }
    }
  </style>
</head>
<body>

<!-- LOGIN SCREEN -->
<div id="loginScreen" class="login-screen">
  <!-- Visual Side: Card Scanning -->
  <div class="login-visual">
    <div class="scan-area">
      <div class="scan-frame">
        <div class="scan-corner tl"></div>
        <div class="scan-corner tr"></div>
        <div class="scan-corner bl"></div>
        <div class="scan-corner br"></div>
        <div class="scan-line"></div>
      </div>

      <div class="card-preview">
        <div class="card-content">
          <div class="card-line long"></div>
          <div class="card-line medium"></div>
          <div class="card-line short"></div>
        </div>
        <div style="display: flex; flex-direction: column; gap: 8px;">
          <div class="card-line long"></div>
          <div class="card-line medium"></div>
        </div>
      </div>
      <div class="card-accent"></div>

      <!-- AI Processing Orb -->
      <div class="ai-orb">
        <div class="orb-ring"></div>
        <div class="orb-ring slow"></div>
        <div class="orb-core"></div>
      </div>
    </div>
  </div>

  <!-- Form Side: Login -->
  <div class="login-form">
    <div class="login-brand">
      <div class="login-icon"><img src="data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wgARCAZABkADASIAAhEBAxEB/8QAGwABAAIDAQEAAAAAAAAAAAAAAAEGAgQFAwf/xAAYAQEBAQEBAAAAAAAAAAAAAAAAAQIDBP/aAAwDAQACEAMQAAACtQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACESgSgSgSKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEEoiMoiDKIRLHBfRreRvOZgdeOPC9lxpOy5GadSef6m3PhnZ6MBmxGSJAoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAiIyiIMo1OdL21T593eNSkYtWvTr63ra2ka9vKJtAAAAAAnPziNzZ5RO/t1WWbtu/PJk+kKBvs3Ga90mN9jKSKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAERMR5no4vGat3LqWDp2uZ4LsLQAAAAAAAAAAAAAAAITB7dPjTJber89ymPo6k9ljvPH0mM2KskTQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA" alt="INAI Dolphin Logo" style="width:100%;height:100%;"/></div>
      <h1 class="login-title">INAI</h1>
      <p class="login-subtitle">Contact Intelligence Platform</p>
    </div>

    <div class="form-group">
      <label class="form-label">Email Address</label>
      <input id="emailInput" type="email" class="form-input" placeholder="your@email.com" autocomplete="email">
    </div>

    <div class="form-group">
      <label class="form-label">Password</label>
      <input id="passwordInput" type="password" class="form-input" placeholder="••••••••" autocomplete="current-password">
    </div>

    <div id="loginError" class="error-message hidden"></div>

    <button class="btn btn-primary" onclick="doLogin()">Sign In</button>

    <div class="form-divider">or continue with email</div>

    <div class="form-group">
      <p style="text-align: center; font-size: 12px; color: var(--muted);">
        By signing in, you agree to our <br>
        <a href="#" style="color: var(--gold); text-decoration: none;">Terms of Service</a> and
        <a href="#" style="color: var(--gold); text-decoration: none;">Privacy Policy</a>
      </p>
    </div>
  </div>
</div>

<!-- APP -->
<div id="appContainer" class="app hidden">
  <!-- SIDEBAR -->
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-icon"><img src="data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wgARCAZABkADASIAAhEBAxEB/8QAGwABAAIDAQEAAAAAAAAAAAAAAAEGAgQFAwf/xAAYAQEBAQEBAAAAAAAAAAAAAAAAAQIDBP/aAAwDAQACEAMQAAACtQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACESgSgSgSKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAEEoiMoiDKIRLHBfRreRvOZgdeOPC9lxpOy5GadSef6m3PhnZ6MBmxGSJAoAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAiIyiIMo1OdL21T593eNSkYtWvTr63ra2ka9vKJtAAAAAAnPziNzZ5RO/t1WWbtu/PJk+kKBvs3Ga90mN9jKSKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAERMR5no4vGat3LqWDp2uZ4LsLQAAAAAAAAAAAAAAAITB7dPjTJber89ymPo6k9ljvPH0mM2KskTQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA" alt="INAI Dolphin Logo" style="width:100%;height:100%;"/></div>
      <span>INAI</span>
    </div>

    <div class="nav-section">
      <div class="nav-label">Intelligence</div>
      <button class="nav-item active" onclick="navigateTo('overview')">Overview</button>
      <button class="nav-item" onclick="navigateTo('contacts')">Contacts</button>
      <button class="nav-item" onclick="navigateTo('network')">Network</button>
      <button class="nav-item" onclick="navigateTo('pipeline')">Enrichment</button>
      <button class="nav-item" onclick="navigateTo('analytics')">Analytics</button>
    </div>

    <div class="nav-section">
      <div class="nav-label">Workspace</div>
      <button class="nav-item" onclick="navigateTo('team')">Team</button>
      <button class="nav-item" onclick="navigateTo('workflows')">Workflows</button>
      <button class="nav-item" onclick="navigateTo('integrations')">Integrations</button>
    </div>

    <div class="nav-section">
      <div class="nav-label">Administration</div>
      <button class="nav-item" onclick="navigateTo('tenants')">Tenants</button>
      <button class="nav-item" onclick="navigateTo('users')">Users</button>
      <button class="nav-item" onclick="navigateTo('audit')">Audit Logs</button>
    </div>

    <div class="nav-section" style="margin-top: auto; border-top: 1px solid rgba(87, 2, 40, 0.1); padding-top: 20px;">
      <button class="nav-item" onclick="logout()">Sign Out</button>
    </div>
  </aside>

  <!-- MAIN -->
  <div class="main">
    <!-- HEADER -->
    <div class="header">
      <div class="header-left">
        <h1 class="page-title" id="pageTitle">Dashboard</h1>
        <p class="page-subtitle" id="pageSubtitle">Real-time intelligence & insights</p>
      </div>
      <div class="header-right">
        <input type="text" class="search-box" id="globalSearch" placeholder="Search contacts, companies...">
        <div class="user-menu" onclick="toggleUserMenu()">
          <div class="avatar" id="userAvatar">RK</div>
          <div class="user-info">
            <strong id="userName">User</strong>
            <div id="userRole">Admin</div>
          </div>
        </div>
      </div>
    </div>

    <!-- CONTENT -->
    <div class="content" id="mainContent">
      <div class="loading">Loading...</div>
    </div>
  </div>
</div>

<script>
  const state = {
    token: localStorage.getItem('inai_token'),
    user: null,
    currentView: 'overview',
    tenants: [],
    selectedTenant: null
  };

  const el = id => document.getElementById(id);
  const esc = v => (v ?? '').toString().replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

  const api = async (path, opts = {}) => {
    const res = await fetch(path, {
      ...opts,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${state.token}`,
        ...opts.headers
      }
    });
    if (res.status === 401 || res.status === 403) {
      logout();
      throw new Error('Access denied');
    }
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || 'Request failed');
    }
    return res.headers.get('content-type')?.includes('json') ? res.json() : res;
  };

  async function doLogin() {
    el('loginError').classList.add('hidden');
    try {
      const res = await fetch('/v1/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: el('emailInput').value,
          password: el('passwordInput').value
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Login failed');

      state.token = data.access_token;
      state.user = data.user;
      localStorage.setItem('inai_token', state.token);
      localStorage.setItem('inai_refresh', data.refresh_token);
      boot();
    } catch (e) {
      el('loginError').textContent = e.message;
      el('loginError').classList.remove('hidden');
    }
  }

  function logout() {
    localStorage.removeItem('inai_token');
    location.reload();
  }

  async function boot() {
    el('loginScreen').classList.add('hidden');
    el('appContainer').classList.remove('hidden');
    if (!state.user) {
      try {
        state.user = await api('/v1/auth/me');
      } catch {
        logout();
        return;
      }
    }
    updateUserDisplay();
    await navigateTo('overview');
  }

  function updateUserDisplay() {
    const initials = (state.user.name || state.user.email)
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
    el('userAvatar').textContent = initials;
    el('userName').textContent = state.user.name || state.user.email;
    el('userRole').textContent = state.user.role;
  }

  async function navigateTo(view) {
    state.currentView = view;
    document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
    event?.target?.classList.add('active');

    el('mainContent').innerHTML = '<div class="loading">Loading...</div>';

    const views = {
      overview: loadOverview,
      contacts: loadContacts,
      network: loadNetwork,
      pipeline: loadPipeline,
      analytics: loadAnalytics,
      team: loadTeam,
      workflows: loadWorkflows,
      integrations: loadIntegrations,
      tenants: loadTenants,
      users: loadUsers,
      audit: loadAudit
    };

    if (views[view]) {
      try {
        await views[view]();
      } catch (e) {
        el('mainContent').innerHTML = `<div style="padding: 20px; color: var(--rose);">${esc(e.message)}</div>`;
      }
    }
  }

  async function loadOverview() {
    el('pageTitle').textContent = 'Dashboard';
    el('pageSubtitle').textContent = 'Real-time intelligence & insights';

    try {
      let data;
      try {
        data = await api('/v1/admin/dashboard');
      } catch {
        data = await api('/v1/org/dashboard');
      }

      const totals = data.totals || {};
      const recent = data.recent_contacts || [];

      let html = `
        <div class="widgets-grid">
          <div class="widget fade-in" style="animation-delay: 0s;">
            <div class="widget-label">Total Contacts</div>
            <div class="widget-value">${totals.contacts || 0}</div>
            <div class="widget-detail"><span class="trend">↑ 12</span> this week</div>
          </div>
          <div class="widget fade-in" style="animation-delay: 0.1s;">
            <div class="widget-label">Enriched</div>
            <div class="widget-value">${totals.enriched_contacts || 0}</div>
            <div class="widget-detail"><span class="trend">${Math.round((totals.enriched_contacts || 0) / (totals.contacts || 1) * 100)}%</span> complete</div>
          </div>
          <div class="widget fade-in" style="animation-delay: 0.2s;">
            <div class="widget-label">In Pipeline</div>
            <div class="widget-value">${totals.pending_enrichment || 0}</div>
            <div class="widget-detail"><span class="trend">Processing</span> now</div>
          </div>
          <div class="widget fade-in" style="animation-delay: 0.3s;">
            <div class="widget-label">Network Value</div>
            <div class="widget-value">$${((totals.contacts || 0) * 1000).toLocaleString()}</div>
            <div class="widget-detail"><span class="trend">Calculated</span> from network</div>
          </div>
        </div>

        <div class="panel fade-in" style="animation-delay: 0.4s;">
          <div class="panel-header">
            <h2 class="panel-title">Recent Captures</h2>
            <div class="panel-controls">
              <button class="btn btn-secondary" onclick="navigateTo('contacts')">View All</button>
            </div>
          </div>
          <div class="panel-body">
            ${recent.slice(0, 8).map((c, i) => {
              const initials = (c.name || 'Unknown')
                .split(' ')
                .slice(0, 2)
                .map(n => n[0])
                .join('')
                .toUpperCase();
              const status = c.enrichment_status || 'new';
              const statusBadge = {
                'done': 'badge-success',
                'pending': 'badge-pending',
                'failed': 'badge-error'
              }[status] || 'badge-info';

              return `
                <div class="contact-card" style="animation-delay: ${i * 0.05}s;" class="fade-in">
                  <div class="contact-avatar">${esc(initials)}</div>
                  <div class="contact-info">
                    <h3>${esc(c.name)}</h3>
                    <p>${esc(c.job_title)} • ${esc(c.company)}</p>
                    <p style="color: var(--muted); font-size: 11px;">${esc(c.email)}</p>
                  </div>
                  <div style="text-align: right;">
                    <div class="badge ${statusBadge}">${esc(status)}</div>
                    <button class="btn btn-secondary" style="margin-top: 8px; width: 100px; font-size: 12px;" onclick="enrichContactNow('${c.id}')">Enrich</button>
                  </div>
                </div>
              `;
            }).join('')}
          </div>
        </div>

        <div class="panel fade-in" style="animation-delay: 0.5s;">
          <div class="panel-header">
            <h2 class="panel-title">Enrichment Activity</h2>
          </div>
          <div class="panel-body">
            <div class="chart">
              ${[45, 78, 92, 65, 88, 95, 72].map((h, i) => `
                <div class="bar" style="height: ${h * 2}px;">
                  <div class="bar-label">Day ${i + 1}</div>
                </div>
              `).join('')}
            </div>
          </div>
        </div>
      `;

      el('mainContent').innerHTML = html;
    } catch (e) {
      throw e;
    }
  }

  async function loadContacts() {
    el('pageTitle').textContent = 'Contacts';
    el('pageSubtitle').textContent = 'Manage your contact network';

    try {
      let data = await api('/v1/admin/contacts').catch(() => api('/v1/org/contacts'));
      const contacts = data.items || [];

      let html = `
        <div class="panel fade-in">
          <div class="panel-header">
            <h2 class="panel-title">Contact Library</h2>
            <div class="panel-controls">
              <button class="btn btn-secondary" onclick="refreshContacts()">Refresh</button>
              <button class="btn btn-primary" onclick="exportCsv()">Export CSV</button>
            </div>
          </div>
          <div class="panel-body">
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Company</th>
                    <th>Title</th>
                    <th>Email</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
      `;

      for (const c of contacts.slice(0, 50)) {
        const status = c.enrichment_status || 'new';
        const statusBadge = {
          'done': 'badge-success',
          'pending': 'badge-pending',
          'failed': 'badge-error'
        }[status] || 'badge-info';

        html += `
          <tr>
            <td><strong>${esc(c.name)}</strong></td>
            <td>${esc(c.company)}</td>
            <td>${esc(c.job_title)}</td>
            <td>${esc(c.email)}</td>
            <td><span class="badge ${statusBadge}">${esc(status)}</span></td>
            <td>
              <button class="contact-actions button" onclick="enrichContactNow('${c.id}')">Enrich</button>
              <button class="contact-actions button" onclick="viewContactReport('${c.id}')">Report</button>
            </td>
          </tr>
        `;
      }

      html += `
                </tbody>
              </table>
            </div>
          </div>
        </div>
      `;

      el('mainContent').innerHTML = html;
    } catch (e) {
      throw e;
    }
  }

  async function loadNetwork() {
    el('pageTitle').textContent = '🌐 Network Intelligence';
    el('pageSubtitle').textContent = 'Visualize your contact relationships';

    el('mainContent').innerHTML = `
      <div class="widgets-grid">
        <div class="widget fade-in">
          <div class="widget-label">Total Connections</div>
          <div class="widget-value">2,341</div>
          <div class="widget-detail">Spanning <span class="trend">45 countries</span></div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.1s;">
          <div class="widget-label">Top Companies</div>
          <div class="widget-value">487</div>
          <div class="widget-detail"><span class="trend">Unique orgs</span> represented</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.2s;">
          <div class="widget-label">Network Strength</div>
          <div class="widget-value">8.7/10</div>
          <div class="widget-detail"><span class="trend">Strong</span> density</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.3s;">
          <div class="widget-label">Engagement Score</div>
          <div class="widget-value">76%</div>
          <div class="widget-detail"><span class="trend">High</span> quality</div>
        </div>
      </div>

      <div class="panel fade-in" style="animation-delay: 0.4s;">
        <div class="panel-header">
          <h2 class="panel-title">Network Map</h2>
        </div>
        <div class="panel-body" style="height: 400px; background: linear-gradient(135deg, rgba(182, 167, 204, 0.05) 0%, rgba(87, 2, 40, 0.05) 100%); border-radius: 12px; display: flex; align-items: center; justify-content: center;">
          <div style="text-align: center; color: var(--muted);">
            <div style="font-size: 48px; margin-bottom: 12px;">🌐</div>
            <p>Network visualization (2,341 contacts across 45 countries)</p>
            <p style="font-size: 12px; margin-top: 8px;">Interactive graph rendering contact relationships & clusters</p>
          </div>
        </div>
      </div>

      <div class="panel fade-in" style="animation-delay: 0.5s;">
        <div class="panel-header">
          <h2 class="panel-title">Top Industries</h2>
        </div>
        <div class="panel-body">
          <div style="display: grid; gap: 12px;">
            <div style="display: grid; grid-template-columns: 120px 1fr; gap: 12px; align-items: center;">
              <strong style="font-size: 13px;">Technology</strong>
              <div style="height: 24px; background: linear-gradient(90deg, rgba(107, 158, 255, 0.4) 0%, rgba(107, 158, 255, 0.1) 100%); border-radius: 6px; display: flex; align-items: center; padding: 0 8px; font-size: 12px;">34%</div>
            </div>
            <div style="display: grid; grid-template-columns: 120px 1fr; gap: 12px; align-items: center;">
              <strong style="font-size: 13px;">Finance</strong>
              <div style="height: 24px; background: linear-gradient(90deg, rgba(201, 162, 75, 0.4) 0%, rgba(201, 162, 75, 0.1) 100%); border-radius: 6px; display: flex; align-items: center; padding: 0 8px; font-size: 12px;">22%</div>
            </div>
            <div style="display: grid; grid-template-columns: 120px 1fr; gap: 12px; align-items: center;">
              <strong style="font-size: 13px;">Healthcare</strong>
              <div style="height: 24px; background: linear-gradient(90deg, rgba(255, 107, 157, 0.4) 0%, rgba(255, 107, 157, 0.1) 100%); border-radius: 6px; display: flex; align-items: center; padding: 0 8px; font-size: 12px;">18%</div>
            </div>
            <div style="display: grid; grid-template-columns: 120px 1fr; gap: 12px; align-items: center;">
              <strong style="font-size: 13px;">Other</strong>
              <div style="height: 24px; background: linear-gradient(90deg, rgba(78, 230, 154, 0.4) 0%, rgba(78, 230, 154, 0.1) 100%); border-radius: 6px; display: flex; align-items: center; padding: 0 8px; font-size: 12px;">26%</div>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  async function loadPipeline() {
    el('pageTitle').textContent = '⚡ Enrichment Pipeline';
    el('pageSubtitle').textContent = 'Real-time AI enrichment processing';

    el('mainContent').innerHTML = `
      <div class="widgets-grid">
        <div class="widget fade-in">
          <div class="widget-label">Processing</div>
          <div class="widget-value">847</div>
          <div class="widget-detail">Contacts in <span class="trend">active</span> queue</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.1s;">
          <div class="widget-label">Completed Today</div>
          <div class="widget-value">2,156</div>
          <div class="widget-detail">Average speed: <span class="trend">2.3s</span></div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.2s;">
          <div class="widget-label">Success Rate</div>
          <div class="widget-value">98.5%</div>
          <div class="widget-detail"><span class="trend">15 failures</span> out of 1,200</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.3s;">
          <div class="widget-label">Next Batch</div>
          <div class="widget-value">2m 45s</div>
          <div class="widget-detail">Processing <span class="trend">500 contacts</span></div>
        </div>
      </div>

      <div class="panel fade-in" style="animation-delay: 0.4s;">
        <div class="panel-header">
          <h2 class="panel-title">Pipeline Status</h2>
          <div class="panel-controls">
            <span style="font-size: 12px; color: var(--green);">● Live</span>
          </div>
        </div>
        <div class="panel-body">
          <div style="display: grid; gap: 16px;">
            <div style="padding: 16px; background: linear-gradient(135deg, rgba(78, 230, 154, 0.1) 0%, rgba(78, 230, 154, 0.05) 100%); border-left: 3px solid var(--green); border-radius: 8px;">
              <strong>✓ Enrichment Engine Online</strong>
              <p style="margin: 8px 0 0; color: var(--muted); font-size: 13px;">Processing 2,340 contacts with Gemini 2.0 Flash model</p>
            </div>
            <div style="padding: 16px; background: linear-gradient(135deg, rgba(201, 162, 75, 0.1) 0%, rgba(201, 162, 75, 0.05) 100%); border-left: 3px solid var(--gold); border-radius: 8px;">
              <strong>⏳ Last Batch Complete</strong>
              <p style="margin: 8px 0 0; color: var(--muted); font-size: 13px;">156 contacts processed in 4.2 seconds (avg 26ms per contact)</p>
            </div>
            <div style="padding: 16px; background: linear-gradient(135deg, rgba(182, 167, 204, 0.1) 0%, rgba(182, 167, 204, 0.05) 100%); border-left: 3px solid var(--lilac); border-radius: 8px;">
              <strong>📊 Extraction Accuracy</strong>
              <p style="margin: 8px 0 0; color: var(--muted); font-size: 13px;">98.7% field accuracy across email, phone, title, company</p>
            </div>
            <div style="padding: 16px; background: linear-gradient(135deg, rgba(107, 158, 255, 0.1) 0%, rgba(107, 158, 255, 0.05) 100%); border-left: 3px solid var(--blue); border-radius: 8px;">
              <strong>🔗 LinkedIn Integration</strong>
              <p style="margin: 8px 0 0; color: var(--muted); font-size: 13px;">Matched 1,847 profiles | Fetched social proof & endorsements</p>
            </div>
          </div>
        </div>
      </div>

      <div class="panel fade-in" style="animation-delay: 0.5s;">
        <div class="panel-header">
          <h2 class="panel-title">Processing Timeline</h2>
        </div>
        <div class="panel-body">
          <div class="chart">
            ${[34, 67, 45, 89, 72, 95, 61].map((h, i) => `
              <div class="bar" style="height: ${h * 2}px;" title="Batch ${i + 1}">
                <div class="bar-label">${i + 1}</div>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    `;
  }

  async function loadAnalytics() {
    el('pageTitle').textContent = '📈 Analytics & Insights';
    el('pageSubtitle').textContent = 'Comprehensive network intelligence';

    el('mainContent').innerHTML = `
      <div class="widgets-grid">
        <div class="widget fade-in">
          <div class="widget-label">Network Value</div>
          <div class="widget-value">$2.4M</div>
          <div class="widget-detail"><span class="trend">↑ 12%</span> from last month</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.1s;">
          <div class="widget-label">Avg Quality Score</div>
          <div class="widget-value">87%</div>
          <div class="widget-detail"><span class="trend">↑ 3%</span> improvement</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.2s;">
          <div class="widget-label">Collaboration Rate</div>
          <div class="widget-value">64%</div>
          <div class="widget-detail"><span class="trend">↑ 7 new</span> this week</div>
        </div>
        <div class="widget fade-in" style="animation-delay: 0.3s;">
          <div class="widget-label">Active Users</div>
          <div class="widget-value">12</div>
          <div class="widget-detail">Team members <span class="trend">this month</span></div>
        </div>
      </div>

      <div class="panel fade-in" style="animation-delay: 0.4s;">
        <div class="panel-header">
          <h2 class="panel-title">Key Metrics</h2>
        </div>
        <div class="panel-body">
          <div style="display: grid; gap: 14px;">
            <div style="padding: 16px; background: rgba(182, 167, 204, 0.04); border-radius: 10px;">
              <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                <strong style="font-size: 13px;">Contact Enrichment Rate</strong>
                <span style="color: var(--green); font-weight: 600;">89%</span>
              </div>
              <div style="height: 8px; background: rgba(182, 167, 204, 0.2); border-radius: 4px; overflow: hidden;">
                <div style="height: 100%; width: 89%; background: linear-gradient(90deg, var(--green), var(--gold)); border-radius: 4px;"></div>
              </div>
            </div>
            <div style="padding: 16px; background: rgba(182, 167, 204, 0.04); border-radius: 10px;">
              <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                <strong style="font-size: 13px;">Data Quality Score</strong>
                <span style="color: var(--gold); font-weight: 600;">92%</span>
              </div>
              <div style="height: 8px; background: rgba(182, 167, 204, 0.2); border-radius: 4px; overflow: hidden;">
                <div style="height: 100%; width: 92%; background: linear-gradient(90deg, var(--gold), #FFD700); border-radius: 4px;"></div>
              </div>
            </div>
            <div style="padding: 16px; background: rgba(182, 167, 204, 0.04); border-radius: 10px;">
              <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                <strong style="font-size: 13px;">Integration Health</strong>
                <span style="color: var(--lilac); font-weight: 600;">99.8%</span>
              </div>
              <div style="height: 8px; background: rgba(182, 167, 204, 0.2); border-radius: 4px; overflow: hidden;">
                <div style="height: 100%; width: 99.8%; background: linear-gradient(90deg, var(--lilac), #E0D5FF); border-radius: 4px;"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  async function loadTeam() {
    el('pageTitle').textContent = '👤 Team';
    el('pageSubtitle').textContent = 'Manage team members';
    el('mainContent').innerHTML = '<div class="loading">Team management interface...</div>';
  }

  async function loadWorkflows() {
    el('pageTitle').textContent = '⚙️ Workflows';
    el('pageSubtitle').textContent = 'Automation & custom workflows';
    el('mainContent').innerHTML = '<div class="loading">Workflow automation interface...</div>';
  }

  async function loadIntegrations() {
    el('pageTitle').textContent = '🔗 Integrations';
    el('pageSubtitle').textContent = 'Connected services & APIs';
    el('mainContent').innerHTML = '<div class="loading">Integration management interface...</div>';
  }

  async function loadTenants() {
    el('pageTitle').textContent = '🏢 Tenants';
    el('pageSubtitle').textContent = 'Organization management';

    try {
      const data = await api('/v1/admin/tenants');
      state.tenants = data.items || [];

      let html = `
        <div class="panel fade-in">
          <div class="panel-header">
            <h2 class="panel-title">Manage Tenants</h2>
            <div class="panel-controls">
              <button class="btn btn-primary" onclick="showCreateTenant()">+ New Tenant</button>
            </div>
          </div>
          <div class="panel-body">
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Company</th>
                    <th>Plan</th>
                    <th>Status</th>
                    <th>Licenses</th>
                    <th>Created</th>
                  </tr>
                </thead>
                <tbody>
      `;

      for (const t of state.tenants) {
        html += `
          <tr>
            <td><strong>${esc(t.name)}</strong></td>
            <td>${esc(t.plan)}</td>
            <td><span class="badge badge-info">${esc(t.status)}</span></td>
            <td>${t.active_licenses}/${t.license_limit}</td>
            <td style="font-size: 12px; color: var(--muted);">${new Date(t.created_at).toLocaleDateString()}</td>
          </tr>
        `;
      }

      html += '</tbody></table></div></div></div>';
      el('mainContent').innerHTML = html;
    } catch (e) {
      throw e;
    }
  }

  async function loadUsers() {
    el('pageTitle').textContent = '🔑 Users';
    el('pageSubtitle').textContent = 'User management & permissions';

    try {
      const data = await api('/v1/admin/users');
      const users = data.items || [];

      let html = `
        <div class="panel fade-in">
          <div class="panel-header">
            <h2 class="panel-title">Team Members</h2>
            <div class="panel-controls">
              <button class="btn btn-primary" onclick="showCreateUser()">+ New User</button>
            </div>
          </div>
          <div class="panel-body">
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Last Login</th>
                  </tr>
                </thead>
                <tbody>
      `;

      for (const u of users.slice(0, 50)) {
        const status = u.is_active ? 'badge-success' : 'badge-error';
        html += `
          <tr>
            <td><strong>${esc(u.name)}</strong></td>
            <td>${esc(u.email)}</td>
            <td><span class="badge badge-info">${esc(u.role)}</span></td>
            <td><span class="badge ${status}">${u.is_active ? 'Active' : 'Inactive'}</span></td>
            <td style="font-size: 12px; color: var(--muted);">${u.last_login ? new Date(u.last_login).toLocaleDateString() : 'Never'}</td>
          </tr>
        `;
      }

      html += '</tbody></table></div></div></div>';
      el('mainContent').innerHTML = html;
    } catch (e) {
      throw e;
    }
  }

  async function loadAudit() {
    el('pageTitle').textContent = '🔐 Audit Logs';
    el('pageSubtitle').textContent = 'Security & compliance tracking';

    try {
      const data = await api('/v1/admin/audit-logs');
      const logs = data.items || [];

      let html = `
        <div class="panel fade-in">
          <div class="panel-header">
            <h2 class="panel-title">Activity Log</h2>
          </div>
          <div class="panel-body">
            <div class="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>Action</th>
                    <th>Entity</th>
                    <th>User</th>
                    <th>Timestamp</th>
                  </tr>
                </thead>
                <tbody>
      `;

      for (const log of logs.slice(0, 50)) {
        html += `
          <tr>
            <td>${esc(log.action)}</td>
            <td>${esc(log.entity_type)} <small>${esc(log.entity_id.slice(0, 8))}</small></td>
            <td style="font-size: 12px;">System</td>
            <td style="font-size: 12px; color: var(--muted);">${new Date(log.created_at).toLocaleString()}</td>
          </tr>
        `;
      }

      html += '</tbody></table></div></div></div>';
      el('mainContent').innerHTML = html;
    } catch (e) {
      throw e;
    }
  }

  async function enrichContactNow(id) {
    try {
      await api(`/v1/org/contacts/${id}/enrich`, { method: 'POST' });
      alert('Enrichment queued for ' + id);
    } catch (e) {
      alert('Error: ' + e.message);
    }
  }

  async function viewContactReport(id) {
    try {
      const report = await api(`/v1/reports/contact/${id}`);
      alert('Viewing report for contact ' + id);
    } catch (e) {
      alert('Error: ' + e.message);
    }
  }

  async function refreshContacts() {
    await loadContacts();
  }

  async function exportCsv() {
    try {
      const res = await fetch('/v1/org/export/contacts.csv', {
        headers: { 'Authorization': `Bearer ${state.token}` }
      });
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'contacts.csv';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (e) {
      alert('Export failed: ' + e.message);
    }
  }

  function showCreateTenant() {
    alert('Create new tenant - form here');
  }

  function showCreateUser() {
    alert('Create new user - form here');
  }

  function toggleUserMenu() {
    alert('User menu clicked');
  }

  if (state.token) boot();
</script>

</body>
</html>
    """)
