export function val(x: unknown): string {
  if (x === null || x === undefined || x === '') return '-';
  if (typeof x === 'number') {
    if (Math.abs(x) >= 100) return x.toFixed(1);
    if (Math.abs(x) >= 10) return x.toFixed(2);
    if (Math.abs(x) >= 1) return x.toFixed(3);
    return x.toFixed(4);
  }
  return String(x);
}

export function formatGreek(x: unknown, greekType: 'delta' | 'gamma' | 'theta' | 'vega' | 'rho' | 'iv'): string {
  if (x === null || x === undefined || x === '' || x === 0) {
    return '<span style="color: #ccc; font-style: italic;">-</span>';
  }
  const formatted = val(x);
  let color = '#333';
  if (greekType === 'delta') color = (Number(x) > 0) ? '#2e7d32' : '#c62828';
  else if (greekType === 'gamma') color = '#1565c0';
  else if (greekType === 'theta') color = (Number(x) < 0) ? '#c62828' : '#2e7d32';
  else if (greekType === 'vega') color = '#6a1b9a';
  else if (greekType === 'rho') color = '#ef6c00';
  else if (greekType === 'iv') color = (Number(x) > 20) ? '#c62828' : (Number(x) > 15 ? '#f57c00' : '#2e7d32');
  return `<span style="color: ${color}; font-weight: 500;">${formatted}</span>`;
}
