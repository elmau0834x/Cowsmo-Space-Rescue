import { createContext, useContext, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import axios from "axios";
import { api, tokenStore } from "../lib/api";
import type { Profile, User } from "../types";

interface AuthContextValue {
  user: User | null;
  profile: Profile | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (data: { email: string; password: string; username: string; display_name: string }) => Promise<void>;
  signOut: () => Promise<void>;
  reloadProfile: () => Promise<void>;
  refreshAccount: () => Promise<void>;
  updateProfile: (data: Partial<Profile> & Record<string, unknown>) => Promise<void>;
}
const AuthContext = createContext<AuthContextValue | null>(null);
const AppLanguageContext = createContext<"es" | "en">("es");

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const profileRequest = useRef(0);

  const reloadProfile = async () => {
    const request = ++profileRequest.current;
    const response = await api.get<Profile>("/profiles/me");
    if (tokenStore.getAccess() && request === profileRequest.current) setProfile(response.data);
  };

  const refreshAccount = async () => {
    const token = tokenStore.getAccess();
    try {
      const response = await api.get<User>("/auth/me");
      if (!tokenStore.getAccess()) return;
      setUser((current) => {
        if (!current || current.id !== response.data.id) return current;
        return current.role === response.data.role && current.status === response.data.status &&
          current.email === response.data.email ? current : response.data;
      });
    } catch (error) {
      if (axios.isAxiosError(error) && error.response?.status === 401 &&
        (!tokenStore.getAccess() || tokenStore.getAccess() === token)) {
        tokenStore.clear();
        profileRequest.current++;
        setUser(null);
        setProfile(null);
      }
      throw error;
    }
  };

  const loadSession = async () => {
    const token = tokenStore.getAccess();
    if (!token) { setLoading(false); return; }
    try {
      const me = await api.get<User>("/auth/me");
      setUser(me.data);
      try { await reloadProfile(); } catch { setProfile(null); }
    } catch {
      tokenStore.clear();
      profileRequest.current++;
      setUser(null);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void loadSession(); }, []);

  useEffect(() => {
    const root = document.documentElement;
    const preference = profile?.preferences?.theme || "system";
    const language = profile?.preferences?.language || "es";
    const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
    const applyPreferences = () => {
      root.dataset.theme = preference === "system"
        ? systemTheme.matches ? "dark" : "light"
        : preference;
      root.lang = language;
    };
    applyPreferences();
    if (preference !== "system") return;
    systemTheme.addEventListener("change", applyPreferences);
    return () => systemTheme.removeEventListener("change", applyPreferences);
  }, [profile?.preferences?.theme, profile?.preferences?.language]);

  const signIn = async (email: string, password: string) => {
    const response = await api.post("/auth/login", {
      email, password, platform: "pwa", device_name: navigator.userAgent.slice(0, 100),
      device_id: `pwa-${navigator.platform || "web"}`,
    });
    profileRequest.current++;
    tokenStore.set(response.data.access_token, response.data.refresh_token);
    const me = await api.get<User>("/auth/me");
    setUser(me.data);
    await reloadProfile();
  };

  const signUp = async (data: { email: string; password: string; username: string; display_name: string }) => {
    await api.post("/auth/register", data);
  };

  const signOut = async () => {
    const refresh = tokenStore.getRefresh();
    try { if (refresh) await api.post("/auth/logout", { refresh_token: refresh }); }
    finally {
      tokenStore.clear();
      profileRequest.current++;
      setUser(null);
      setProfile(null);
    }
  };

  const updateProfile = async (data: Partial<Profile> & Record<string, unknown>) => {
    const request = ++profileRequest.current;
    const response = await api.patch<Profile>("/profiles/me", data);
    if (tokenStore.getAccess() && request === profileRequest.current) setProfile(response.data);
  };

  const value = useMemo(() => ({
    user, profile, loading, signIn, signUp, signOut, reloadProfile, refreshAccount, updateProfile,
  }), [user, profile, loading]);

  return <AuthContext.Provider value={value}>
    <AppLanguageContext.Provider value={profile?.preferences?.language || "es"}>
      {children}
    </AppLanguageContext.Provider>
  </AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth debe utilizarse dentro de AuthProvider");
  return context;
}

export function useAppLanguage(): "es" | "en" {
  return useContext(AppLanguageContext);
}
