// Utility functions for formatting and calculations
/**
 * Format a value for display, handling null/undefined values and number formatting
 */
export function formatValue(x) {
    if (x === null || x === undefined || x === '')
        return '-';
    if (typeof x === 'number') {
        // Format numbers with appropriate decimal places
        if (Math.abs(x) >= 100)
            return x.toFixed(1);
        if (Math.abs(x) >= 10)
            return x.toFixed(2);
        if (Math.abs(x) >= 1)
            return x.toFixed(3);
        return x.toFixed(4);
    }
    return String(x);
}
/**
 * Format Greek values with appropriate coloring based on type and value
 */
export function formatGreek(x, greekType) {
    if (x === null || x === undefined || x === 0) {
        return '<span style="color: #ccc; font-style: italic;">-</span>';
    }
    const formatted = formatValue(x);
    let color = '#333';
    switch (greekType) {
        case 'delta':
            color = x > 0 ? '#2e7d32' : '#c62828';
            break;
        case 'gamma':
            color = '#1565c0';
            break;
        case 'theta':
            color = x < 0 ? '#c62828' : '#2e7d32';
            break;
        case 'vega':
            color = '#6a1b9a';
            break;
        case 'rho':
            color = '#ef6c00';
            break;
        case 'iv':
            color = x > 20 ? '#c62828' : (x > 15 ? '#f57c00' : '#2e7d32');
            break;
    }
    return `<span style="color: ${color}; font-weight: 500;">${formatted}</span>`;
}
/**
 * Compute interpretation label based on price change and change in OI
 */
export function computeInterpretationLabel(pc, coi) {
    const priceUp = typeof pc === 'number' ? pc > 0 : (parseFloat(String(pc)) || 0) > 0;
    const oiUp = typeof coi === 'number' ? coi > 0 : (parseFloat(String(coi)) || 0) > 0;
    let label;
    if (!priceUp && !oiUp) {
        label = 'Long Liquidation';
    }
    else if (!priceUp && oiUp) {
        label = 'Short Buildup';
    }
    else if (priceUp && oiUp) {
        label = 'Short Covering';
    }
    else {
        label = 'Long Buildup';
    }
    return {
        label,
        trendUp: (label === 'Long Liquidation' || label === 'Short Buildup'),
        arrow: (label === 'Long Liquidation' || label === 'Short Buildup') ? '↑' : '↓',
        className: (label === 'Long Liquidation' || label === 'Short Buildup') ? 'interp-up' : 'interp-down'
    };
}
/**
 * Find ATM (At The Money) index based on strike price and spot price
 */
export function findATMIndex(rows, spotPrice) {
    if (!spotPrice || rows.length === 0)
        return -1;
    let atmIndex = -1;
    let minDiff = Number.MAX_VALUE;
    rows.forEach((row, index) => {
        const diff = Math.abs(row.strike - spotPrice);
        if (diff < minDiff) {
            minDiff = diff;
            atmIndex = index;
        }
    });
    return atmIndex;
}
/**
 * Type-safe DOM element selector with proper typing
 */
export function getElement(selector, parent = document) {
    const element = parent.querySelector(selector);
    if (!element) {
        throw new Error(`Element not found: ${selector}`);
    }
    return element;
}
/**
 * Type-safe DOM element selector that returns null if not found
 */
export function queryElement(selector, parent = document) {
    return parent.querySelector(selector);
}
/**
 * Create a DOM element with proper typing and attributes
 */
export function createElement(tagName, options) {
    return document.createElement(tagName, options);
}
//# sourceMappingURL=formatters.js.map