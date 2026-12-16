import axios from "axios";
import type { AxiosError, InternalAxiosRequestConfig } from "axios";

export const API_URL = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "/api/v1" : "http://127.0.0.1:8000/api/v1");

export const api = axios.create({
  baseURL: API_URL,
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

const ACCESS_KEY = "cowsmo.access";
const REFRESH_KEY = "cowsmo.refresh";

class RateLimitWaitError extends Error {
  constructor(readonly remainingSeconds: number) {
    super(`Demasiadas solicitudes. Inténtalo de nuevo en ${remainingSeconds} segundos.`);
    this.name = "RateLimitWaitError";
  }
}

const rateLimitUntil = new Map<string, number>();
const requestKey = (config: InternalAxiosRequestConfig) => `${config.method || "get"}:${config.url || ""}`;
let refreshRetryAfterUntil = 0;

export const tokenStore = {
  getAccess: () => localStorage.getItem(ACCESS_KEY),
  getRefresh: () => localStorage.getItem(REFRESH_KEY),
  set: (access: string, refresh?: string) => {
    refreshRetryAfterUntil = 0;
    localStorage.setItem(ACCESS_KEY, access);
    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
  },
  clear: () => {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const now = Date.now();
  for (const [key, until] of rateLimitUntil) if (until <= now) rateLimitUntil.delete(key);
  const until = rateLimitUntil.get(requestKey(config));
  if (until && until > now) throw new RateLimitWaitError(Math.ceil((until - now) / 1000));
  const token = tokenStore.getAccess();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshPromise: Promise<string | null> | null = null;

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    if (error.response?.status === 429 && error.config) {
      const seconds = Number(error.response.headers?.["retry-after"]);
      if (Number.isFinite(seconds) && seconds > 0) {
        // Add one second for clock and transport delay; never retry automatically.
        rateLimitUntil.set(requestKey(error.config), Date.now() + (Math.ceil(seconds) + 1) * 1000);
      }
    }
    const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
    if (error.response?.status !== 401 || !original || original._retry || original.url?.includes("/auth/refresh")) {
      return Promise.reject(error);
    }
    const refresh = tokenStore.getRefresh();
    if (!refresh) return Promise.reject(error);
    if (refreshRetryAfterUntil > Date.now()) {
      return Promise.reject(new RateLimitWaitError(Math.ceil((refreshRetryAfterUntil - Date.now()) / 1000)));
    }
    original._retry = true;
    if (!refreshPromise) {
      refreshPromise = axios.post(`${API_URL}/auth/refresh`, { refresh_token: refresh })
        .then((response) => {
          const access = response.data.access_token as string;
          const nextRefresh = response.data.refresh_token as string;
          refreshRetryAfterUntil = 0;
          tokenStore.set(access, nextRefresh);
          return access;
        })
        .catch((refreshError: unknown) => {
          if (axios.isAxiosError(refreshError) && refreshError.response?.status === 429) {
            const seconds = Number(refreshError.response.headers?.["retry-after"]);
            if (Number.isFinite(seconds) && seconds > 0) {
              refreshRetryAfterUntil = Date.now() + (Math.ceil(seconds) + 1) * 1000;
            }
            return null;
          }
          tokenStore.clear();
          return null;
        })
        .finally(() => { refreshPromise = null; });
    }
    const nextAccess = await refreshPromise;
    if (!nextAccess) {
      if (refreshRetryAfterUntil > Date.now()) {
        return Promise.reject(new RateLimitWaitError(Math.ceil((refreshRetryAfterUntil - Date.now()) / 1000)));
      }
      return Promise.reject(error);
    }
    original.headers.Authorization = `Bearer ${nextAccess}`;
    return api(original);
  }
);

export function getApiError(error: unknown): string {
  if (error instanceof RateLimitWaitError) return error.message;
  if (axios.isAxiosError(error)) {
    if (error.response?.status === 429) {
      const retryAfter = error.response.headers?.["retry-after"];
      const seconds = Number(retryAfter);
      if (Number.isFinite(seconds) && seconds > 0) {
        return `Demasiadas solicitudes. Inténtalo de nuevo en ${Math.ceil(seconds)} segundos.`;
      }
      return "Demasiadas solicitudes. Inténtalo de nuevo más tarde.";
    }
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((item) => item.msg).join(", ");
    if (detail && typeof detail === "object" && "message" in detail) return String(detail.message);
    if (!error.response) return "No se pudo conectar con Cowsmo Backend. Comprueba que FastAPI esté ejecutándose.";
    return `Error ${error.response.status}: ${error.response.statusText || "solicitud no válida"}`;
  }
  return error instanceof Error ? error.message : "Ocurrió un error inesperado.";
}
