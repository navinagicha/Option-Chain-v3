import { getStatus, postLogin, getSymbols, getExpiries, getOptionChain } from '@services/api';
import { val, formatGreek } from '@utils/formatters';

export class OptionChainApp {
  exSel: HTMLSelectElement;
  symSel: HTMLSelectElement;
  expSel: HTMLSelectElement;
  limitStrikesInput: HTMLInputElement;
  loadBtn: HTMLButtonElement;
  loginBtn: HTMLButtonElement;
  refreshBtn: HTMLButtonElement;
  statusSpan: HTMLElement;
  chainBody: HTMLElement;
  summaryDiv: HTMLElement;
  userSpan: HTMLElement;
  refreshInterval: any;
  lastRefreshTime: Date | null;
  consecutiveErrors: number;
  currentRefreshRate: number;
  readonly REFRESH_INTERVAL_MS = 1000;
  readonly FALLBACK_REFRESH_MS = 5000;
  readonly MAX_CONSECUTIVE_ERRORS = 5;

  constructor() {
    this.exSel = document.getElementById('exchange') as HTMLSelectElement;
    this.symSel = document.getElementById('symbol') as HTMLSelectElement;
    this.expSel = document.getElementById('expiry') as HTMLSelectElement;
    this.limitStrikesInput = document.getElementById('limitStrikes') as HTMLInputElement;
    this.loadBtn = document.getElementById('load') as HTMLButtonElement;
    this.loginBtn = document.getElementById('doLogin') as HTMLButtonElement;
    this.refreshBtn = document.getElementById('refreshNow') as HTMLButtonElement;
    this.statusSpan = document.getElementById('status') as HTMLElement;
    this.chainBody = document.querySelector('#chain tbody') as HTMLElement;
    this.summaryDiv = document.getElementById('summary') as HTMLElement;
    this.userSpan = document.getElementById('user') as HTMLElement;
    this.refreshInterval = null;
    this.lastRefreshTime = null;
    this.consecutiveErrors = 0;
    this.currentRefreshRate = this.REFRESH_INTERVAL_MS;
  }

  async init() {
    this.attachEvents();
    const connected = await this.updateStatus();
    if (connected) {
      this.exSel.value = 'NFO';
      await this.loadSymbols();
      const options = Array.from(this.symSel.options).map(o => o.value);
      if (options.includes('NIFTY')) this.symSel.value = 'NIFTY';
      await this.loadExpiries();
      const weeklyWeekday = 1;
      let selected: string | null = null;
      for (const e of Array.from(this.expSel.options).map(o => o.value)) {
        const d = new Date(e);
        if (d.getDay() === weeklyWeekday) { selected = e; break; }
      }
      if (selected) this.expSel.value = selected;
      await this.loadChain();
      this.startAutoRefresh();
    }
    setInterval(() => this.updateRefreshStatus(), 1000);
  }

  attachEvents() {
    this.exSel.addEventListener('change', () => { this.stopAutoRefresh(); this.loadSymbols(); });
    this.symSel.addEventListener('change', () => { this.stopAutoRefresh(); this.loadExpiries(); });
    this.expSel.addEventListener('change', () => { this.stopAutoRefresh(); this.startAutoRefresh(); });
    this.loadBtn.addEventListener('click', () => { this.stopAutoRefresh(); this.loadChain().then(() => this.startAutoRefresh()).catch(console.error); });
    this.loginBtn.addEventListener('click', () => { this.doLogin(); });
    this.refreshBtn.addEventListener('click', async () => {
      if (this.exSel.value && this.symSel.value && this.expSel.value) {
        this.refreshBtn.disabled = true;
        this.refreshBtn.textContent = 'Refreshing...';
        try {
          await this.loadChain();
          this.lastRefreshTime = new Date();
          this.consecutiveErrors = 0;
          this.adjustRefreshRate(true);
        } catch (error) {
          console.error('Manual refresh error:', error);
          this.adjustRefreshRate(false);
          alert('Refresh failed: ' + (error as Error).message);
        } finally {
          this.refreshBtn.textContent = 'Refresh Now';
          this.refreshBtn.disabled = false;
          this.updateRefreshStatus();
        }
      }
    });
  }

  async updateStatus() {
    try {
      const s = await getStatus();
      this.statusSpan.textContent = s.connected ? 'Connected' : 'Disconnected';
      if (s.connected && s.user) {
        const u = s.user;
        this.userSpan.textContent = `User: ${u.user_id || '-'} | ${u.user_name || '-'} | ${u.email || '-'}`;
      } else {
        this.userSpan.textContent = 'User: -';
      }
      return s.connected as boolean;
    } catch {
      this.statusSpan.textContent = 'Disconnected';
      this.userSpan.textContent = 'User: -';
      return false;
    }
  }

  async doLogin() {
    try {
      const body = await postLogin();
      await this.updateStatus();
      if (body && body.user) {
        const u = body.user;
        this.userSpan.textContent = `User: ${u.user_id || '-'} | ${u.user_name || '-'} | ${u.email || '-'}`;
      }
    } catch {
      await this.updateStatus();
      return;
    }
    this.exSel.value = 'NFO';
    await this.loadSymbols();
    const options = Array.from(this.symSel.options).map(o => o.value);
    if (options.includes('NIFTY')) this.symSel.value = 'NIFTY';
    await this.loadExpiries();
    const weeklyWeekday = 1;
    let selected: string | null = null;
    for (const e of Array.from(this.expSel.options).map(o => o.value)) {
      const d = new Date(e);
      if (d.getDay() === weeklyWeekday) { selected = e; break; }
    }
    this.expSel.value = selected || this.expSel.value;
    await this.loadChain();
  }

  adjustRefreshRate(success: boolean) {
    if (success) this.currentRefreshRate = this.REFRESH_INTERVAL_MS; else this.currentRefreshRate = this.FALLBACK_REFRESH_MS;
  }

  startAutoRefresh() {
    this.stopAutoRefresh();
    this.consecutiveErrors = 0;
    this.currentRefreshRate = this.REFRESH_INTERVAL_MS;
    if (this.exSel.value && this.symSel.value && this.expSel.value) {
      const scheduleNextRefresh = () => {
        this.refreshInterval = setTimeout(async () => {
          if (!this.isMarketOpen()) {
            const statusDiv = document.getElementById('refreshStatus');
            if (statusDiv) {
              statusDiv.textContent = 'Market Closed - Auto-refresh paused';
              statusDiv.style.color = '#ff9800';
            }
            scheduleNextRefresh();
            return;
          }
          try {
            const now = new Date();
            await this.loadChain();
            this.lastRefreshTime = now;
            this.consecutiveErrors = 0;
            this.adjustRefreshRate(true);
          } catch (error) {
            console.error('Auto-refresh error:', error);
            this.consecutiveErrors++;
            this.adjustRefreshRate(false);
            if (this.consecutiveErrors >= this.MAX_CONSECUTIVE_ERRORS) {
              this.stopAutoRefresh();
              alert('Auto-refresh stopped due to repeated errors. Please check your connection and try again.');
              return;
            }
          }
          scheduleNextRefresh();
        }, this.currentRefreshRate);
      };
      scheduleNextRefresh();
      this.loadChain().catch(console.error);
    }
  }

  stopAutoRefresh() {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval);
      this.refreshInterval = null;
      this.refreshBtn.disabled = true;
      this.consecutiveErrors = 0;
    }
    this.updateRefreshStatus();
  }

  updateRefreshStatus() {
    const statusDiv = document.getElementById('refreshStatus');
    if (!statusDiv) {
      const newStatusDiv = document.createElement('div');
      newStatusDiv.id = 'refreshStatus';
      newStatusDiv.style.cssText = 'margin-left: 12px; font-size: 12px; color: #666;';
      document.querySelector('.row')?.appendChild(newStatusDiv);
    }
    const statusDivUpdated = document.getElementById('refreshStatus') as HTMLElement;
    const marketOpen = this.isMarketOpen();
    const refreshRate = this.currentRefreshRate / 1000;
    if (this.refreshInterval && this.lastRefreshTime) {
      const timeSinceLastRefresh = Math.floor((Date.now() - this.lastRefreshTime.getTime()) / 1000);
      const timeUntilNext = Math.max(0, refreshRate - timeSinceLastRefresh);
      statusDivUpdated.textContent = `Auto-refresh: ON (${timeUntilNext}s, ${refreshRate}s rate) | Market: ${marketOpen ? 'OPEN' : 'CLOSED'}`;
      statusDivUpdated.style.color = marketOpen ? '#4caf50' : '#ff9800';
    } else if (this.refreshInterval) {
      statusDivUpdated.textContent = `Auto-refresh: ON (starting..., ${refreshRate}s rate) | Market: ${marketOpen ? 'OPEN' : 'CLOSED'}`;
      statusDivUpdated.style.color = '#ff9800';
    } else {
      statusDivUpdated.textContent = `Auto-refresh: OFF | Market: ${marketOpen ? 'OPEN' : 'CLOSED'}`;
      statusDivUpdated.style.color = marketOpen ? '#f44336' : '#666';
    }
  }

  isMarketOpen() {
    const now = new Date();
    const day = now.getDay();
    const hour = now.getHours();
    const minute = now.getMinutes();
    if (day >= 1 && day <= 5) {
      const marketOpen = hour * 60 + minute >= 9 * 60 + 15;
      const marketClose = hour * 60 + minute <= 15 * 60 + 30;
      return marketOpen && marketClose;
    }
    return false;
  }

  async loadSymbols() {
    const ex = this.exSel.value;
    const data = await getSymbols(ex);
    this.symSel.innerHTML = '';
    data.symbols.forEach((s: string) => {
      const opt = document.createElement('option');
      opt.value = s; opt.textContent = s; this.symSel.appendChild(opt);
    });
    await this.loadExpiries();
  }

  async loadExpiries() {
    const ex = this.exSel.value;
    const sym = this.symSel.value;
    if (!sym) return;
    const data = await getExpiries(ex, sym);
    this.expSel.innerHTML = '';
    data.expiries.forEach((e: string) => {
      const opt = document.createElement('option');
      opt.value = e; opt.textContent = e; this.expSel.appendChild(opt);
    });
  }

  async loadChain() {
    const ex = this.exSel.value;
    const sym = this.symSel.value;
    const exp = this.expSel.value;
    const n = parseInt(this.limitStrikesInput.value, 10) || 50;
    const greeksStatus = document.getElementById('greeksStatus') as HTMLElement;
    greeksStatus.innerHTML = '<span class="greeks-loading">Calculating Greeks...</span>';
    const data = await getOptionChain(ex, sym, exp, n);
    const rows = data.data as any[];
    this.chainBody.innerHTML = '';
    const hasGreeks = rows.some(r => r.CE_Delta !== null && r.CE_Delta !== undefined && r.CE_Delta !== '');
    greeksStatus.innerHTML = hasGreeks ? '<span class="greeks-available">Greeks Available</span>' : '<span class="greeks-unavailable">Greeks Unavailable</span>';
    let atmIndex = -1;
    let minDiff = Number.MAX_VALUE;
    rows.forEach((r, i) => {
      const diff = Math.abs(Number(r.strike) - (data.summary.Spot_LTP || Number(r.strike)));
      if (diff < minDiff) { minDiff = diff; atmIndex = i; }
    });
    rows.forEach((r, i) => {
      const tr = document.createElement('tr');
      if (i === atmIndex) tr.className = 'atm';
      tr.innerHTML = `
        <td>${formatGreek(r.CE_Delta, 'delta')}</td>
        <td>${formatGreek(r.CE_Gamma, 'gamma')}</td>
        <td>${formatGreek(r.CE_Theta, 'theta')}</td>
        <td>${formatGreek(r.CE_Vega, 'vega')}</td>
        <td>${formatGreek(r.CE_Rho, 'rho')}</td>
        <td>${val(r.CE_oi)}</td>
        <td>${val(r.CE_coi)}</td>
        <td>${val(r.CE_v)}</td>
        <td>${formatGreek(r.CE_IV, 'iv')}</td>
        <td>${val(r.CE_lp)}</td>
        <td>${val(r.CE_pc)}</td>
        <td>${val(r.CE_bp1)}</td>
        <td>${val(r.CE_sp1)}</td>
        <td>${val(r.CE_sq1)}</td>
        ${`<td class="interpretation">${this.computeInterpretationLabel(r.CE_pc, r.CE_coi)}</td>`}
        <td class="strike-column">${val(r.strike)}</td>
        <td>${val(r.PE_bp1)}</td>
        <td>${val(r.PE_sp1)}</td>
        <td>${val(r.PE_sp1)}</td>
        <td>${val(r.PE_sq1)}</td>
        <td>${val(r.PE_pc)}</td>
        <td>${val(r.PE_lp)}</td>
        <td>${formatGreek(r.PE_IV, 'iv')}</td>
        <td>${val(r.PE_v)}</td>
        <td>${val(r.PE_coi)}</td>
        <td>${val(r.PE_oi)}</td>
        <td>${formatGreek(r.PE_Rho, 'rho')}</td>
        <td>${formatGreek(r.PE_Vega, 'vega')}</td>
        <td>${formatGreek(r.PE_Theta, 'theta')}</td>
        <td>${formatGreek(r.PE_Gamma, 'gamma')}</td>
        <td>${formatGreek(r.PE_Delta, 'delta')}</td>
        ${`<td class="interpretation">${this.computeInterpretationLabel(r.PE_pc, r.PE_coi)}</td>`}
      `;
      this.chainBody.appendChild(tr);
    });
    this.summaryDiv.textContent = `Spot: ${data.summary.Spot_LTP || '-'} | Fut: ${data.summary.Future_LTP || '-'} | OI CE: ${data.summary.Total_OI_CE} | OI PE: ${data.summary.Total_OI_PE}`;
    this.updateRefreshStatus();
  }

  computeInterpretationLabel(pc: any, coi: any) {
    const priceUp = typeof pc === 'number' ? pc > 0 : (parseFloat(pc) || 0) > 0;
    const oiUp = typeof coi === 'number' ? coi > 0 : (parseFloat(coi) || 0) > 0;
    if (priceUp && oiUp) return 'Long Buildup';
    if (priceUp && !oiUp) return 'Short Covering';
    if (!priceUp && oiUp) return 'Short Buildup';
    return 'Long Liquidation';
  }
}
