/**
 * Main application class
 */
export declare class OptionChainApp {
    private state;
    private elements;
    constructor();
    /**
     * Initialize event listeners
     */
    private initializeEventListeners;
    /**
     * Handle exchange change
     */
    private handleExchangeChange;
    /**
     * Handle symbol change
     */
    private handleSymbolChange;
    /**
     * Handle load button click
     */
    private handleLoadClick;
    /**
     * Handle login button click
     */
    private handleLoginClick;
    /**
     * Update connection status
     */
    private updateConnectionStatus;
    /**
     * Update user info display
     */
    private updateUserDisplay;
    /**
     * Update Greeks status display
     */
    private updateGreeksStatus;
    /**
     * Get current status from server
     */
    getStatus(): Promise<boolean>;
    /**
     * Login to the system
     */
    login(): Promise<void>;
    /**
     * Load symbols for the selected exchange
     */
    loadSymbols(): Promise<void>;
    /**
     * Load expiries for the selected symbol
     */
    loadExpiries(): Promise<void>;
    /**
     * Load option chain data
     */
    loadOptionChain(): Promise<void>;
    /**
     * Render option chain data in the table
     */
    private renderOptionChain;
    /**
     * Render a single option chain row
     */
    private renderOptionChainRow;
    /**
     * Render CE interpretation cell
     */
    private renderInterpretationCE;
    /**
     * Render PE interpretation cell
     */
    private renderInterpretationPE;
    /**
     * Update summary display
     */
    private updateSummary;
    /**
     * Initialize the application
     */
    initialize(): Promise<void>;
}
//# sourceMappingURL=OptionChainApp.d.ts.map