export interface OptionRow {
  CE_Delta: number | null | string;
  CE_Gamma: number | null | string;
  CE_Theta: number | null | string;
  CE_Vega: number | null | string;
  CE_Rho: number | null | string;
  CE_oi: number | null | string;
  CE_coi: number | null | string;
  CE_v: number | null | string;
  CE_IV: number | null | string;
  CE_lp: number | null | string;
  CE_pc: number | null | string;
  CE_bp1: number | null | string;
  CE_sp1: number | null | string;
  CE_sq1: number | null | string;
  PE_bp1: number | null | string;
  PE_sp1: number | null | string;
  PE_sq1: number | null | string;
  PE_pc: number | null | string;
  PE_lp: number | null | string;
  PE_IV: number | null | string;
  PE_v: number | null | string;
  PE_coi: number | null | string;
  PE_oi: number | null | string;
  PE_Rho: number | null | string;
  PE_Vega: number | null | string;
  PE_Theta: number | null | string;
  PE_Gamma: number | null | string;
  PE_Delta: number | null | string;
  strike: number | string;
}

export interface OptionChainSummary {
  Spot_LTP?: number | null;
  Future_LTP?: number | null;
  Total_OI_CE?: number | null;
  Total_OI_PE?: number | null;
}

export interface OptionChainResponse {
  data: OptionRow[];
  summary: OptionChainSummary;
}

export interface StatusResponse {
  connected: boolean;
  user?: {
    user_id?: string;
    user_name?: string;
    email?: string;
  } | null;
}
