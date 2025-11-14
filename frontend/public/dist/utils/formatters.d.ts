import type { GreekType, InterpretationLabel } from '../types/option-chain';
/**
 * Format a value for display, handling null/undefined values and number formatting
 */
export declare function formatValue(x: unknown): string;
/**
 * Format Greek values with appropriate coloring based on type and value
 */
export declare function formatGreek(x: number | null | undefined, greekType: GreekType): string;
/**
 * Compute interpretation label based on price change and change in OI
 */
export declare function computeInterpretationLabel(pc: number | string, coi: number | string): InterpretationLabel;
/**
 * Find ATM (At The Money) index based on strike price and spot price
 */
export declare function findATMIndex(rows: Array<{
    strike: number;
}>, spotPrice?: number): number;
/**
 * Type-safe DOM element selector with proper typing
 */
export declare function getElement<T extends HTMLElement = HTMLElement>(selector: string, parent?: Document | HTMLElement): T;
/**
 * Type-safe DOM element selector that returns null if not found
 */
export declare function queryElement<T extends HTMLElement = HTMLElement>(selector: string, parent?: Document | HTMLElement): T | null;
/**
 * Create a DOM element with proper typing and attributes
 */
export declare function createElement<K extends keyof HTMLElementTagNameMap>(tagName: K, options?: ElementCreationOptions): HTMLElementTagNameMap[K];
//# sourceMappingURL=formatters.d.ts.map