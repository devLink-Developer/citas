import { create } from "zustand";

import { api, setAccessToken } from "../services/api/client";
import { clearTokens, readAccessToken, readRefreshToken, saveTokens } from "../services/storage/secureTokens";
import type { AuthResponse, User } from "../types/api";

type SessionState = {
  bootstrapped: boolean;
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  hydrate: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  setAuth: (auth: AuthResponse) => Promise<void>;
};

export const useSessionStore = create<SessionState>((set, get) => ({
  bootstrapped: false,
  user: null,
  accessToken: null,
  refreshToken: null,
  hydrate: async () => {
    const [accessToken, refreshToken] = await Promise.all([readAccessToken(), readRefreshToken()]);
    if (!accessToken || !refreshToken) {
      set({ bootstrapped: true, accessToken: null, refreshToken: null, user: null });
      return;
    }
    setAccessToken(accessToken);
    try {
      const user = await api.get<User>("auth/me/");
      set({ bootstrapped: true, accessToken, refreshToken, user });
    } catch {
      await clearTokens();
      set({ bootstrapped: true, accessToken: null, refreshToken: null, user: null });
    }
  },
  login: async (email, password) => {
    const auth = await api.post<AuthResponse>("auth/login/", { email, password });
    await get().setAuth(auth);
  },
  register: async (email, password) => {
    await api.post("auth/register/", {
      email,
      password,
      accepted_terms: true,
      accepted_ai_processing: true
    });
    await get().login(email, password);
  },
  setAuth: async (auth) => {
    await saveTokens(auth.access, auth.refresh);
    setAccessToken(auth.access);
    set({ user: auth.user, accessToken: auth.access, refreshToken: auth.refresh, bootstrapped: true });
  },
  logout: async () => {
    const refresh = get().refreshToken;
    try {
      if (refresh) {
        await api.post("auth/logout/", { refresh });
      }
    } finally {
      await clearTokens();
      setAccessToken(null);
      set({ user: null, accessToken: null, refreshToken: null, bootstrapped: true });
    }
  }
}));
