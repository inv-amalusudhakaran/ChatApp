import api from './api';

const BACKEND_BASE = 'http://127.0.0.1:8000';

export const googleAuthUrl = `${BACKEND_BASE}/api/auth/google/`;

export function parseTokensFromHash() {
  const hash = window.location.hash.slice(1);
  if (!hash) return null;
  const params = new URLSearchParams(hash);
  const access = params.get('access');
  const refresh = params.get('refresh');
  const userStr = params.get('user');
  if (!access || !refresh) return null;
  let user = null;
  if (userStr) {
    try {
      user = JSON.parse(decodeURIComponent(userStr));
    } catch {
      user = null;
    }
  }
  return { access, refresh, user };
}

export function storeTokensFromHash() {
  const data = parseTokensFromHash();
  if (!data) return false;
  localStorage.setItem('access', data.access);
  localStorage.setItem('refresh', data.refresh);
  if (data.user) {
    localStorage.setItem('user', JSON.stringify(data.user));
  }
  window.history.replaceState(null, '', window.location.pathname + window.location.search);
  return true;
}

export async function login(email, password) {
  const { data } = await api.post('login/', { email, password });
  if (!data.success || !data.data) {
    throw new Error(data.message || 'Login failed');
  }
  const { user, access, refresh } = data.data;
  localStorage.setItem('access', access);
  localStorage.setItem('refresh', refresh);
  if (user) {
    localStorage.setItem('user', JSON.stringify(user));
  }
  return data;
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem('user');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function logout() {
  localStorage.removeItem('access');
  localStorage.removeItem('refresh');
  localStorage.removeItem('user');
}

export function isAuthenticated() {
  return !!localStorage.getItem('access');
}
