const API_BASE = 'http://127.0.0.1:8000';

async function request(path: string, init?: RequestInit): Promise<any> {
  const url = path.startsWith('/api/') ? `${API_BASE}${path}` : path;
  const res = await fetch(url, init);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function getStatus() {
  return request('/api/status');
}

export function postLogin() {
  return request('/api/login', { method: 'POST' });
}

export function getSymbols(exchange: string) {
  return request(`/api/symbols?exchange=${exchange}`);
}

export function getExpiries(exchange: string, symbol: string) {
  const sym = encodeURIComponent(symbol);
  return request(`/api/expiries?exchange=${exchange}&symbol=${sym}`);
}

export function getOptionChain(exchange: string, symbol: string, expiry: string, limitStrikes: number) {
  const sym = encodeURIComponent(symbol);
  return request(`/api/option-chain?exchange=${exchange}&symbol=${sym}&expiry=${expiry}&limitStrikes=${limitStrikes}`);
}
