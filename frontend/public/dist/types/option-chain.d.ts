export interface OptionChainSummary {
    Spot_LTP?: number;
    Future_LTP?: number;
    Total_OI_CE: number;
    Total_OI_PE: number;
}
export interface OptionChainData {
    data: OptionChainRow[];
    summary: OptionChainSummary;
}
export interface OptionChainRow {
    strike: number;
    CE_Delta?: number;
    CE_Gamma?: number;
    CE_Theta?: number;
    CE_Vega?: number;
    CE_Rho?: number;
    CE_oi: number;
    CE_coi: number;
    CE_v: number;
    CE_IV?: number;
    CE_lp: number;
    CE_pc: number;
    CE_bp1: number;
    CE_sp1: number;
    CE_sq1: number;
    PE_Delta?: number;
    PE_Gamma?: number;
    PE_Theta?: number;
    PE_Vega?: number;
    PE_Rho?: number;
    PE_oi: number;
    PE_coi: number;
    PE_v: number;
    PE_IV?: number;
    PE_lp: number;
    PE_pc: number;
    PE_bp1: number;
    PE_sp1: number;
    PE_sq1: number;
}
export interface UserInfo {
    user_id?: string;
    user_name?: string;
    email?: string;
}
export interface StatusResponse {
    connected: boolean;
    user?: UserInfo;
}
export interface LoginResponse {
    user?: UserInfo;
}
export interface SymbolsResponse {
    symbols: string[];
}
export interface ExpiriesResponse {
    expiries: string[];
}
export interface OptionChainRequest {
    exchange: string;
    symbol: string;
    expiry: string;
    limitStrikes: number;
}
export type GreekType = 'delta' | 'gamma' | 'theta' | 'vega' | 'rho' | 'iv';
export interface InterpretationLabel {
    label: string;
    trendUp: boolean;
    arrow: string;
    className: string;
}
//# sourceMappingURL=option-chain.d.ts.map