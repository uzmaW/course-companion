'use client';
import { createContext, useContext, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import { api } from '@/lib/api';

interface AuthContextType {
  token: string | null;
  learnerId: string | null;
  learnerName: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name: string) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { token, learnerId, learnerName, setAuth, logout: storeLogout } = useAuthStore();
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    if (token) {
      setIsAuthenticated(true);
    } else {
      setIsAuthenticated(false);
    }
  }, [token]);

  const login = async (email: string, password: string) => {
    try {
      const data = await api.auth.login(email, password);
      setAuth(data.access_token, data.refresh_token, email.split('@')[0]);
      setIsAuthenticated(true);
      router.push('/');
    } catch (error) {
      throw error;
    }
  };

  const register = async (email: string, password: string, name: string) => {
    try {
      const data = await api.auth.register(email, password, name);
      setAuth(data.access_token, data.refresh_token, name);
      setIsAuthenticated(true);
      router.push('/');
    } catch (error) {
      throw error;
    }
  };

  const handleLogout = () => {
    storeLogout();
    setIsAuthenticated(false);
    router.push('/login');
  };

  const refreshToken = async () => {
    if (refreshing || !learnerId) return;
    setRefreshing(true);
    try {
      // Use stored refresh token to get new access token
      const refreshTok = useAuthStore.getState().token;
      const resp = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: refreshTok }),
      });
      if (resp.ok) {
        const data = await resp.json();
        setAuth(data.access_token, data.refresh_token, useAuthStore.getState().learnerName || '');
      } else {
        handleLogout();
      }
    } catch {
      handleLogout();
    } finally {
      setRefreshing(false);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        learnerId,
        learnerName,
        isAuthenticated,
        login,
        register,
        logout: handleLogout,
        refreshToken,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}