// API service layer for option chain data fetching
/**
 * API configuration
 */
const API_CONFIG = {
    baseUrl: 'http://127.0.0.1:8000',
    timeout: 30000, // 30 seconds
    retries: 3
};
/**
 * Custom error class for API errors
 */
export class ApiError extends Error {
    constructor(message, statusCode, response) {
        super(message);
        this.statusCode = statusCode;
        this.response = response;
        this.name = 'ApiError';
    }
}
/**
 * Fetch wrapper with error handling and timeout
 */
async function fetchWithTimeout(url, options = {}, timeout = API_CONFIG.timeout) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);
    try {
        const response = await fetch(url, {
            ...options,
            signal: controller.signal
        });
        clearTimeout(timeoutId);
        return response;
    }
    catch (error) {
        clearTimeout(timeoutId);
        if (error instanceof Error && error.name === 'AbortError') {
            throw new ApiError('Request timeout');
        }
        throw error;
    }
}
/**
 * Fetch JSON data with error handling
 */
async function fetchJSON(url, options = {}) {
    const apiUrl = url.startsWith('/api/') ? `${API_CONFIG.baseUrl}${url}` : url;
    let response;
    let retries = 0;
    while (retries < API_CONFIG.retries) {
        try {
            response = await fetchWithTimeout(apiUrl, options);
            if (!response.ok) {
                const errorText = await response.text();
                throw new ApiError(`HTTP ${response.status}: ${errorText}`, response.status, response);
            }
            return await response.json();
        }
        catch (error) {
            if (error instanceof ApiError && error.statusCode && error.statusCode >= 400 && error.statusCode < 500) {
                // Don't retry client errors
                throw error;
            }
            retries++;
            if (retries >= API_CONFIG.retries) {
                throw error;
            }
            // Wait before retry (exponential backoff)
            await new Promise(resolve => setTimeout(resolve, 1000 * Math.pow(2, retries - 1)));
        }
    }
    throw new ApiError('Max retries exceeded');
}
/**
 * API service for option chain operations
 */
export const optionChainService = {
    /**
     * Get server status
     */
    async getStatus() {
        return fetchJSON('/api/status');
    },
    /**
     * Login to the system
     */
    async login() {
        return fetchJSON('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
    },
    /**
     * Get available symbols for an exchange
     */
    async getSymbols(exchange) {
        return fetchJSON(`/api/symbols?exchange=${encodeURIComponent(exchange)}`);
    },
    /**
     * Get available expiries for a symbol
     */
    async getExpiries(exchange, symbol) {
        return fetchJSON(`/api/expiries?exchange=${encodeURIComponent(exchange)}&symbol=${encodeURIComponent(symbol)}`);
    },
    /**
     * Get option chain data
     */
    async getOptionChain(params) {
        const queryParams = new URLSearchParams({
            exchange: params.exchange,
            symbol: params.symbol,
            expiry: params.expiry,
            limitStrikes: params.limitStrikes.toString()
        });
        return fetchJSON(`/api/option-chain?${queryParams.toString()}`);
    }
};
//# sourceMappingURL=api.js.map