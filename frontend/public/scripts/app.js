// Option Chain Analysis Application
class OptionChainApp {
    constructor() {
        this.apiBaseUrl = 'http://127.0.0.1:8000/api';
        this.refreshInterval = null;
        this.currentSymbol = 'NIFTY';
        this.isAutoRefresh = true;
        
        this.init();
    }

    init() {
        this.loadApp();
        this.setupEventListeners();
        this.startAutoRefresh();
    }

    loadApp() {
        const appContainer = document.getElementById('app');
        appContainer.innerHTML = this.getAppHTML();
        this.loadOptionChain();
    }

    getAppHTML() {
        return `
            <div class="container-fluid">
                <header class="bg-primary text-white p-3 mb-4">
                    <div class="row align-items-center">
                        <div class="col-md-6">
                            <h1 class="h3 mb-0">Option Chain Analysis</h1>
                        </div>
                        <div class="col-md-6 text-end">
                            <div class="btn-group" role="group">
                                <select id="symbolSelect" class="form-select form-select-sm d-inline-block w-auto">
                                    <option value="NIFTY">NIFTY</option>
                                    <option value="BANKNIFTY">BANKNIFTY</option>
                                    <option value="FINNIFTY">FINNIFTY</option>
                                </select>
                                <button id="refreshBtn" class="btn btn-light btn-sm">
                                    <i class="bi bi-arrow-clockwise"></i> Refresh
                                </button>
                                <button id="autoRefreshBtn" class="btn btn-light btn-sm active">
                                    <i class="bi bi-play-fill"></i> Auto
                                </button>
                            </div>
                        </div>
                    </div>
                </header>

                <div id="marketStatus" class="alert alert-info d-none"></div>
                <div id="errorAlert" class="alert alert-danger d-none"></div>

                <div class="table-responsive">
                    <table id="optionChainTable" class="table table-sm table-striped">
                        <thead class="table-dark">
                            <tr>
                                <th>Strike Price</th>
                                <th>CE LTP</th>
                                <th>CE Change</th>
                                <th>CE OI</th>
                                <th>CE OI Change</th>
                                <th>CE Volume</th>
                                <th>CE IV</th>
                                <th>CE Delta</th>
                                <th>CE Gamma</th>
                                <th>CE Theta</th>
                                <th>CE Vega</th>
                                <th>CE Interpretation</th>
                                <th>Strike</th>
                                <th>PE Interpretation</th>
                                <th>PE Vega</th>
                                <th>PE Theta</th>
                                <th>PE Gamma</th>
                                <th>PE Delta</th>
                                <th>PE IV</th>
                                <th>PE Volume</th>
                                <th>PE OI Change</th>
                                <th>PE OI</th>
                                <th>PE Change</th>
                                <th>PE LTP</th>
                            </tr>
                        </thead>
                        <tbody id="optionChainBody">
                            <tr>
                                <td colspan="24" class="text-center">
                                    <div class="spinner-border" role="status">
                                        <span class="visually-hidden">Loading...</span>
                                    </div>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <footer class="mt-4 text-center text-muted">
                    <small>Last updated: <span id="lastUpdated">-</span></small>
                </footer>
            </div>
        `;
    }

    setupEventListeners() {
        document.getElementById('refreshBtn').addEventListener('click', () => {
            this.loadOptionChain();
        });

        document.getElementById('autoRefreshBtn').addEventListener('click', (e) => {
            this.toggleAutoRefresh(e.target);
        });

        document.getElementById('symbolSelect').addEventListener('change', (e) => {
            this.currentSymbol = e.target.value;
            this.loadOptionChain();
        });
    }

    toggleAutoRefresh(button) {
        this.isAutoRefresh = !this.isAutoRefresh;
        
        if (this.isAutoRefresh) {
            button.classList.add('active');
            button.innerHTML = '<i class="bi bi-play-fill"></i> Auto';
            this.startAutoRefresh();
        } else {
            button.classList.remove('active');
            button.innerHTML = '<i class="bi bi-pause-fill"></i> Auto';
            this.stopAutoRefresh();
        }
    }

    startAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }
        
        this.refreshInterval = setInterval(() => {
            if (this.isAutoRefresh) {
                this.loadOptionChain();
            }
        }, 1000); // 1 second refresh
    }

    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }

    async loadOptionChain() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/option-chain/${this.currentSymbol}`);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            this.renderOptionChain(data);
            this.updateLastUpdated();
            this.hideError();
            
        } catch (error) {
            console.error('Error loading option chain:', error);
            this.showError('Failed to load option chain data. Please check if the backend server is running.');
            
            // Fallback to 5-second refresh on error
            if (this.isAutoRefresh) {
                this.stopAutoRefresh();
                this.refreshInterval = setInterval(() => {
                    if (this.isAutoRefresh) {
                        this.loadOptionChain();
                    }
                }, 5000);
            }
        }
    }

    renderOptionChain(data) {
        const tbody = document.getElementById('optionChainBody');
        
        if (!data || !data.data || data.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="24" class="text-center text-muted">No data available</td></tr>';
            return;
        }

        const html = data.data.map(strike => this.renderStrikeRow(strike, data.summary?.Spot_LTP)).join('');
        tbody.innerHTML = html;
    }

    renderStrikeRow(strike, spotPrice) {
        const isATM = Math.abs(strike.strike - spotPrice) <= 50;
        const atmClass = isATM ? 'table-warning' : '';
        
        return `
            <tr class="${atmClass}">
                <td><strong>${strike.strike}</strong></td>
                
                <!-- CE Side -->
                <td class="${this.getPriceClass(strike.CE_lp)}">${strike.CE_lp || '-'}</td>
                <td class="${this.getPriceClass(strike.CE_pc)}">${strike.CE_pc || '-'}</td>
                <td>${strike.CE_oi || '-'}</td>
                <td class="${this.getOIClass(strike.CE_coi)}">${strike.CE_coi || '-'}</td>
                <td>${strike.CE_v || '-'}</td>
                <td>${strike.CE_IV || '-'}</td>
                <td>${strike.CE_Delta || '-'}</td>
                <td>${strike.CE_Gamma || '-'}</td>
                <td>${strike.CE_Theta || '-'}</td>
                <td>${strike.CE_Vega || '-'}</td>
                <td class="${this.getInterpretationClass(strike.CE_interpretation, false)}">${strike.CE_interpretation || '-'}</td>
                
                <!-- Strike Price -->
                <td><strong>${strike.strike}</strong></td>
                
                <!-- PE Side -->
                <td class="${this.getInterpretationClass(strike.PE_interpretation, true)}">${strike.PE_interpretation || '-'}</td>
                <td>${strike.PE_Vega || '-'}</td>
                <td>${strike.PE_Theta || '-'}</td>
                <td>${strike.PE_Gamma || '-'}</td>
                <td>${strike.PE_Delta || '-'}</td>
                <td>${strike.PE_IV || '-'}</td>
                <td>${strike.PE_v || '-'}</td>
                <td class="${this.getOIClass(strike.PE_coi)}">${strike.PE_coi || '-'}</td>
                <td>${strike.PE_oi || '-'}</td>
                <td class="${this.getPriceClass(strike.PE_pc)}">${strike.PE_pc || '-'}</td>
                <td class="${this.getPriceClass(strike.PE_lp)}">${strike.PE_lp || '-'}</td>
            </tr>
        `;
    }

    getPriceClass(value) {
        if (typeof value === 'number') {
            return value > 0 ? 'text-success' : value < 0 ? 'text-danger' : '';
        }
        return '';
    }

    getOIClass(value) {
        if (typeof value === 'number') {
            return value > 0 ? 'bg-success text-white' : value < 0 ? 'bg-danger text-white' : '';
        }
        return '';
    }

    getInterpretationClass(interpretation, isPut = false) {
        if (!interpretation) return '';
        
        if (isPut) {
            // For PUT options, logic is inverted compared to CALLS
            // Long Buildup (Price ↑, OI ↑) = Bearish = Red/↓
            // Short Buildup (Price ↓, OI ↑) = Bullish = Green/↑
            // Long Liquidation (Price ↓, OI ↓) = Bullish = Green/↑
            // Short Covering (Price ↑, OI ↓) = Bearish = Red/↓
            const upTrends = ['Short Buildup', 'Long Liquidation'];
            const downTrends = ['Long Buildup', 'Short Covering'];
            
            if (upTrends.includes(interpretation)) {
                return 'bg-success text-white';
            } else if (downTrends.includes(interpretation)) {
                return 'bg-danger text-white';
            }
        } else {
            // CE logic (original)
            const upTrends = ['Long Buildup', 'Short Covering'];
            const downTrends = ['Long Liquidation', 'Short Buildup'];
            
            if (upTrends.includes(interpretation)) {
                return 'bg-success text-white';
            } else if (downTrends.includes(interpretation)) {
                return 'bg-danger text-white';
            }
        }
        
        return '';
    }

    updateLastUpdated() {
        document.getElementById('lastUpdated').textContent = new Date().toLocaleTimeString();
    }

    showError(message) {
        const errorAlert = document.getElementById('errorAlert');
        errorAlert.textContent = message;
        errorAlert.classList.remove('d-none');
    }

    hideError() {
        const errorAlert = document.getElementById('errorAlert');
        errorAlert.classList.add('d-none');
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new OptionChainApp();
});