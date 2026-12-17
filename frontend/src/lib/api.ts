/**
 * Centralized API client for SkillWise AI backend.
 * Uses Vite's /api proxy in development or VITE_API_BASE_URL in production.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

export function getStoredToken(): string | null {
  return localStorage.getItem('skillwise_token') || sessionStorage.getItem('skillwise_token');
}

export function setStoredToken(token: string, rememberMe = true): void {
  if (rememberMe) {
    localStorage.setItem('skillwise_token', token);
    sessionStorage.removeItem('skillwise_token');
  } else {
    sessionStorage.setItem('skillwise_token', token);
    localStorage.removeItem('skillwise_token');
  }
}

export function clearStoredToken(): void {
  localStorage.removeItem('skillwise_token');
  sessionStorage.removeItem('skillwise_token');
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});

  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const errJson = await res.json();
      if (typeof errJson.detail === 'string') {
        detail = errJson.detail;
      } else if (Array.isArray(errJson.detail) && errJson.detail[0]?.msg) {
        detail = errJson.detail[0].msg;
      }
    } catch {
      // ignore non-json error body
    }
    if (res.status === 401) {
      clearStoredToken();
    }
    throw new ApiError(detail, res.status);
  }

  return res.json() as Promise<T>;
}
