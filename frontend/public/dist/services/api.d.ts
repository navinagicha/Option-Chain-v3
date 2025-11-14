import type { OptionChainData, StatusResponse, LoginResponse, SymbolsResponse, ExpiriesResponse, OptionChainRequest } from '../types/option-chain';
/**
 * Custom error class for API errors
 */
export declare class ApiError extends Error {
    statusCode?: number | undefined;
    response?: Response | undefined;
    constructor(message: string, statusCode?: number | undefined, response?: Response | undefined);
}
/**
 * API service for option chain operations
 */
export declare const optionChainService: {
    /**
     * Get server status
     */
    readonly getStatus: () => Promise<StatusResponse>;
    /**
     * Login to the system
     */
    readonly login: () => Promise<LoginResponse>;
    /**
     * Get available symbols for an exchange
     */
    readonly getSymbols: (exchange: string) => Promise<SymbolsResponse>;
    /**
     * Get available expiries for a symbol
     */
    readonly getExpiries: (exchange: string, symbol: string) => Promise<ExpiriesResponse>;
    /**
     * Get option chain data
     */
    readonly getOptionChain: (params: OptionChainRequest) => Promise<OptionChainData>;
};
//# sourceMappingURL=api.d.ts.map