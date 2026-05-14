'use client';
import { create } from 'zustand';

interface AuthState {
  token: string | null;
  learnerId: string | null;
  learnerName: string | null;
  setAuth: (token: string, learnerId: string, name: string) => void;
  logout: () => void;
  isAuthenticated: () => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: typeof window !== 'undefined' ? localStorage.getItem('token') : null,
  learnerId: typeof window !== 'undefined' ? localStorage.getItem('learnerId') : null,
  learnerName: typeof window !== 'undefined' ? localStorage.getItem('learnerName') : null,
  setAuth: (token, learnerId, name) => {
    localStorage.setItem('token', token);
    localStorage.setItem('learnerId', learnerId);
    localStorage.setItem('learnerName', name);
    set({ token, learnerId, learnerName });
  },
  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('learnerId');
    localStorage.removeItem('learnerName');
    set({ token: null, learnerId: null, learnerName: null });
  },
  isAuthenticated: () => !!get().token,
}));
