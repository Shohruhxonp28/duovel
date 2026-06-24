/**
 * Auth store — manages user authentication state.
 */
"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { User } from "@/types";
import { api } from "@/lib/api";

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  language: string;

  setUser: (user: User) => void;
  setLanguage: (lang: string) => void;
  login: (access: string, refresh: string, user: User) => void;
  logout: () => Promise<void>;
  fetchMe: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,
      language: "en",

      setUser: (user) => set({ user, isAuthenticated: true }),

      setLanguage: (lang) => {
        set({ language: lang });
        if (typeof window !== "undefined") {
          localStorage.setItem("language", lang);
        }
      },

      login: (access, refresh, user) => {
        api.setAuth(access, refresh);
        set({ user, isAuthenticated: true, language: user.language });
        if (typeof window !== "undefined") {
          localStorage.setItem("language", user.language);
        }
      },

      logout: async () => {
        try {
          await api.logout();
        } catch {}
        set({ user: null, isAuthenticated: false });
      },

      fetchMe: async () => {
        if (!api.isAuthenticated()) return;
        set({ isLoading: true });
        try {
          const user = await api.getMe();
          set({ user, isAuthenticated: true });
        } catch {
          set({ user: null, isAuthenticated: false });
          api.clearAuth();
        } finally {
          set({ isLoading: false });
        }
      },
    }),
    {
      name: "duovel-auth",
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
        language: state.language,
      }),
    }
  )
);
