// Main application component for Option Chain
import { optionChainService } from '../services/api';
import { formatValue, formatGreek, computeInterpretationLabel, findATMIndex, getElement, createElement } from '../utils/formatters';
/**
 * Main application class
 */
export class OptionChainApp {
    constructor() {
        this.state = {
            isConnected: false,
            userInfo: undefined,
            selectedExchange: 'NFO',
            selectedSymbol: '',
            selectedExpiry: '',
            limitStrikes: 50,
            optionChainData: null,
            greeksStatus: 'unavailable'
        };
        // Initialize DOM elements
        this.elements = {
            statusSpan: getElement('#status'),
            userSpan: getElement('#user'),
            greeksStatusSpan: getElement('#greeksStatus'),
            exchangeSelect: getElement('#exchange'),
            symbolSelect: getElement('#symbol'),
            expirySelect: getElement('#expiry'),
            limitStrikesInput: getElement('#limitStrikes'),
            loadButton: getElement('#load'),
            loginButton: getElement('#doLogin'),
            chainBody: getElement('#chain tbody'),
            summaryDiv: getElement('#summary')
        };
        this.initializeEventListeners();
    }
    /**
     * Initialize event listeners
     */
    initializeEventListeners() {
        this.elements.exchangeSelect.addEventListener('change', () => this.handleExchangeChange());
        this.elements.symbolSelect.addEventListener('change', () => this.handleSymbolChange());
        this.elements.loadButton.addEventListener('click', () => this.handleLoadClick());
        this.elements.loginButton.addEventListener('click', () => this.handleLoginClick());
    }
    /**
     * Handle exchange change
     */
    async handleExchangeChange() {
        this.state.selectedExchange = this.elements.exchangeSelect.value;
        await this.loadSymbols();
    }
    /**
     * Handle symbol change
     */
    async handleSymbolChange() {
        this.state.selectedSymbol = this.elements.symbolSelect.value;
        await this.loadExpiries();
    }
    /**
     * Handle load button click
     */
    async handleLoadClick() {
        this.state.limitStrikes = parseInt(this.elements.limitStrikesInput.value, 10) || 50;
        await this.loadOptionChain();
    }
    /**
     * Handle login button click
     */
    async handleLoginClick() {
        await this.login();
    }
    /**
     * Update connection status
     */
    updateConnectionStatus(connected) {
        this.state.isConnected = connected;
        this.elements.statusSpan.textContent = connected ? 'Connected' : 'Disconnected';
    }
    /**
     * Update user info display
     */
    updateUserDisplay(user) {
        if (user && this.state.isConnected) {
            this.elements.userSpan.textContent = `User: ${user.user_id || '-'} | ${user.user_name || '-'} | ${user.email || '-'}`;
        }
        else {
            this.elements.userSpan.textContent = 'User: -';
        }
    }
    /**
     * Update Greeks status display
     */
    updateGreeksStatus(status) {
        this.state.greeksStatus = status;
        let statusHtml;
        switch (status) {
            case 'loading':
                statusHtml = '<span class="greeks-loading">Calculating Greeks...</span>';
                break;
            case 'available':
                statusHtml = '<span class="greeks-available">Greeks Available</span>';
                break;
            case 'unavailable':
                statusHtml = '<span class="greeks-unavailable">Greeks Unavailable</span>';
                break;
            case 'error':
                statusHtml = '<span class="greeks-unavailable">Error loading Greeks</span>';
                break;
            default:
                statusHtml = '';
        }
        this.elements.greeksStatusSpan.innerHTML = statusHtml;
    }
    /**
     * Get current status from server
     */
    async getStatus() {
        try {
            const status = await optionChainService.getStatus();
            this.updateConnectionStatus(status.connected);
            this.updateUserDisplay(status.user);
            return status.connected;
        }
        catch (error) {
            this.updateConnectionStatus(false);
            this.updateUserDisplay(undefined);
            console.error('Error getting status:', error);
            return false;
        }
    }
    /**
     * Login to the system
     */
    async login() {
        try {
            const response = await optionChainService.login();
            await this.getStatus();
            if (response.user) {
                this.updateUserDisplay(response.user);
            }
            // Auto-load symbols after login
            this.elements.exchangeSelect.value = 'NFO';
            await this.loadSymbols();
            // Select NIFTY if available
            const options = Array.from(this.elements.symbolSelect.options).map(o => o.value);
            if (options.includes('NIFTY')) {
                this.elements.symbolSelect.value = 'NIFTY';
            }
            await this.loadExpiries();
            // Select weekly expiry (Monday)
            const weeklyWeekday = 1;
            let selectedExpiry = null;
            for (const expiry of Array.from(this.elements.expirySelect.options).map(o => o.value)) {
                const date = new Date(expiry);
                if (date.getDay() === weeklyWeekday) {
                    selectedExpiry = expiry;
                    break;
                }
            }
            if (selectedExpiry) {
                this.elements.expirySelect.value = selectedExpiry;
            }
            await this.loadOptionChain();
        }
        catch (error) {
            await this.getStatus();
            console.error('Login error:', error);
            alert('Login failed: ' + (error instanceof Error ? error.message : 'Unknown error'));
        }
    }
    /**
     * Load symbols for the selected exchange
     */
    async loadSymbols() {
        try {
            const data = await optionChainService.getSymbols(this.state.selectedExchange);
            // Clear and repopulate symbol select
            this.elements.symbolSelect.innerHTML = '';
            data.symbols.forEach(symbol => {
                const option = createElement('option');
                option.value = symbol;
                option.textContent = symbol;
                this.elements.symbolSelect.appendChild(option);
            });
            // Load expiries for the first symbol
            if (data.symbols.length > 0) {
                this.state.selectedSymbol = data.symbols[0] || '';
                await this.loadExpiries();
            }
        }
        catch (error) {
            console.error('Error loading symbols:', error);
            alert('Error loading symbols: ' + (error instanceof Error ? error.message : 'Unknown error'));
        }
    }
    /**
     * Load expiries for the selected symbol
     */
    async loadExpiries() {
        if (!this.state.selectedSymbol)
            return;
        try {
            const data = await optionChainService.getExpiries(this.state.selectedExchange, this.state.selectedSymbol);
            // Clear and repopulate expiry select
            this.elements.expirySelect.innerHTML = '';
            data.expiries.forEach(expiry => {
                const option = createElement('option');
                option.value = expiry;
                option.textContent = expiry;
                this.elements.expirySelect.appendChild(option);
            });
            // Set first expiry as selected
            if (data.expiries.length > 0) {
                this.state.selectedExpiry = data.expiries[0] || '';
            }
        }
        catch (error) {
            console.error('Error loading expiries:', error);
            alert('Error loading expiries: ' + (error instanceof Error ? error.message : 'Unknown error'));
        }
    }
    /**
     * Load option chain data
     */
    async loadOptionChain() {
        if (!this.state.selectedSymbol || !this.state.selectedExpiry) {
            alert('Please select symbol and expiry');
            return;
        }
        this.updateGreeksStatus('loading');
        try {
            const data = await optionChainService.getOptionChain({
                exchange: this.state.selectedExchange,
                symbol: this.state.selectedSymbol,
                expiry: this.state.selectedExpiry,
                limitStrikes: this.state.limitStrikes
            });
            this.state.optionChainData = data;
            this.renderOptionChain(data);
            // Check if Greeks are available
            const hasGreeks = data.data.some(row => row.CE_Delta !== null && row.CE_Delta !== undefined);
            this.updateGreeksStatus(hasGreeks ? 'available' : 'unavailable');
            // Debug info
            console.log(`Loaded ${data.data.length} strikes with Greeks: ${hasGreeks}`);
            if (hasGreeks && data.data.length > 0) {
                const atmIndex = findATMIndex(data.data, data.summary.Spot_LTP);
                if (atmIndex >= 0) {
                    const atmRow = data.data[atmIndex];
                    if (atmRow) {
                        console.log(`Sample ATM Greeks - CE_Delta: ${atmRow.CE_Delta}, PE_Delta: ${atmRow.PE_Delta}`);
                    }
                }
            }
        }
        catch (error) {
            this.updateGreeksStatus('error');
            console.error('Error loading option chain:', error);
            alert('Error loading option chain: ' + (error instanceof Error ? error.message : 'Unknown error'));
            throw error;
        }
    }
    /**
     * Render option chain data in the table
     */
    renderOptionChain(data) {
        const rows = data.data;
        // Find ATM index
        const atmIndex = findATMIndex(rows, data.summary.Spot_LTP);
        // Clear existing rows
        this.elements.chainBody.innerHTML = '';
        // Render each row
        rows.forEach((row, index) => {
            const tr = createElement('tr');
            if (index === atmIndex) {
                tr.className = 'atm';
            }
            tr.innerHTML = this.renderOptionChainRow(row);
            this.elements.chainBody.appendChild(tr);
        });
        // Update summary
        this.updateSummary(data.summary);
    }
    /**
     * Render a single option chain row
     */
    renderOptionChainRow(row) {
        return `
      <td>${formatGreek(row.CE_Delta, 'delta')}</td>
      <td>${formatGreek(row.CE_Gamma, 'gamma')}</td>
      <td>${formatGreek(row.CE_Theta, 'theta')}</td>
      <td>${formatGreek(row.CE_Vega, 'vega')}</td>
      <td>${formatGreek(row.CE_Rho, 'rho')}</td>
      <td>${formatValue(row.CE_oi)}</td>
      <td>${formatValue(row.CE_coi)}</td>
      <td>${formatValue(row.CE_v)}</td>
      <td>${formatGreek(row.CE_IV, 'iv')}</td>
      <td>${formatValue(row.CE_lp)}</td>
      <td>${formatValue(row.CE_pc)}</td>
      <td>${formatValue(row.CE_bp1)}</td>
      <td>${formatValue(row.CE_sp1)}</td>
      <td>${formatValue(row.CE_sq1)}</td>
      ${this.renderInterpretationCE(row)}
      <td class="strike-column">${formatValue(row.strike)}</td>
      <td>${formatValue(row.PE_bp1)}</td>
      <td>${formatValue(row.PE_sp1)}</td>
      <td>${formatValue(row.PE_sp1)}</td>
      <td>${formatValue(row.PE_sq1)}</td>
      <td>${formatValue(row.PE_pc)}</td>
      <td>${formatValue(row.PE_lp)}</td>
      <td>${formatGreek(row.PE_IV, 'iv')}</td>
      <td>${formatValue(row.PE_v)}</td>
      <td>${formatValue(row.PE_coi)}</td>
      <td>${formatValue(row.PE_oi)}</td>
      <td>${formatGreek(row.PE_Rho, 'rho')}</td>
      <td>${formatGreek(row.PE_Vega, 'vega')}</td>
      <td>${formatGreek(row.PE_Theta, 'theta')}</td>
      <td>${formatGreek(row.PE_Gamma, 'gamma')}</td>
      <td>${formatGreek(row.PE_Delta, 'delta')}</td>
      ${this.renderInterpretationPE(row)}
    `;
    }
    /**
     * Render CE interpretation cell
     */
    renderInterpretationCE(row) {
        const interpretation = computeInterpretationLabel(row.CE_pc, row.CE_coi);
        const trendUp = (interpretation.label === 'Long Liquidation' || interpretation.label === 'Short Buildup');
        const cls = trendUp ? 'interp-up' : 'interp-down';
        const arrow = trendUp ? '↑' : '↓';
        return `<td class="interpretation ${cls}"><span>${arrow} ${interpretation.label}</span></td>`;
    }
    /**
     * Render PE interpretation cell
     */
    renderInterpretationPE(row) {
        const interpretation = computeInterpretationLabel(row.PE_pc, row.PE_coi);
        const trendUp = (interpretation.label === 'Long Buildup' || interpretation.label === 'Short Covering');
        const cls = trendUp ? 'interp-up' : 'interp-down';
        const arrow = trendUp ? '↑' : '↓';
        return `<td class="interpretation ${cls}"><span>${arrow} ${interpretation.label}</span></td>`;
    }
    /**
     * Update summary display
     */
    updateSummary(summary) {
        this.elements.summaryDiv.textContent =
            `Spot: ${formatValue(summary.Spot_LTP)} | ` +
                `Fut: ${formatValue(summary.Future_LTP)} | ` +
                `OI CE: ${formatValue(summary.Total_OI_CE)} | ` +
                `OI PE: ${formatValue(summary.Total_OI_PE)}`;
    }
    /**
     * Initialize the application
     */
    async initialize() {
        try {
            const connected = await this.getStatus();
            if (connected) {
                // Auto-load if already connected
                this.elements.exchangeSelect.value = 'NFO';
                await this.loadSymbols();
                const options = Array.from(this.elements.symbolSelect.options).map(o => o.value);
                if (options.includes('NIFTY')) {
                    this.elements.symbolSelect.value = 'NIFTY';
                    // Update state and trigger expiry loading
                    this.state.selectedSymbol = 'NIFTY';
                    await this.loadExpiries();
                    // Select weekly expiry (Monday)
                    const weeklyWeekday = 1;
                    let selectedExpiry = null;
                    for (const expiry of Array.from(this.elements.expirySelect.options).map(o => o.value)) {
                        const date = new Date(expiry);
                        if (date.getDay() === weeklyWeekday) {
                            selectedExpiry = expiry;
                            break;
                        }
                    }
                    if (selectedExpiry) {
                        this.elements.expirySelect.value = selectedExpiry;
                        this.state.selectedExpiry = selectedExpiry;
                    }
                    await this.loadOptionChain();
                }
            }
        }
        catch (error) {
            console.error('Initialization error:', error);
            alert('Initialization failed: ' + (error instanceof Error ? error.message : 'Unknown error'));
        }
    }
}
//# sourceMappingURL=OptionChainApp.js.map