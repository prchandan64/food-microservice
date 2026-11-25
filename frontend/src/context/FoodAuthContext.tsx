import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { foodApi } from '../api/foodClient';
import { FoodAuthModal } from '../components/food/FoodAuthModal';

export interface FoodUser {
  user_id: string;
  email: string;
  full_name: string;
  role: 'STUDENT' | 'VENDOR' | 'ADMIN';
  student_reference?: string | null;
}

interface FoodAuthContextType {
  token: string | null;
  user: FoodUser | null;
  role: 'STUDENT' | 'VENDOR' | 'ADMIN';
  isAuthenticated: boolean;
  isLoading: boolean;
  isAuthModalOpen: boolean;
  openAuthModal: () => void;
  closeAuthModal: () => void;
  loginWithCredentials: (usernameOrEmail: string, password?: string) => Promise<void>;
  demoLogin: (persona: 'student_alex' | 'student_maya' | 'vendor_chef' | 'admin_sarah') => Promise<void>;
  logout: () => void;
  refreshProfile: () => Promise<void>;
}

const FoodAuthContext = createContext<FoodAuthContextType | undefined>(undefined);

export const FoodAuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(() => {
    return localStorage.getItem('food_auth_token') || localStorage.getItem('transit_auth_token');
  });

  const [user, setUser] = useState<FoodUser | null>(() => {
    const saved = localStorage.getItem('food_user_summary');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch {
        return null;
      }
    }
    return null;
  });

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState<boolean>(false);

  const openAuthModal = useCallback(() => setIsAuthModalOpen(true), []);
  const closeAuthModal = useCallback(() => setIsAuthModalOpen(false), []);

  const role: 'STUDENT' | 'VENDOR' | 'ADMIN' = (user?.role as any) || 'STUDENT';

  const refreshProfile = useCallback(async () => {
    const currentToken = localStorage.getItem('food_auth_token') || localStorage.getItem('transit_auth_token');
    if (!currentToken) {
      setUser(null);
      setIsLoading(false);
      return;
    }

    try {
      setIsLoading(true);
      const me = await foodApi.getCurrentUser();
      if (me) {
        const uSummary: FoodUser = {
          user_id: me.user_id,
          email: me.email,
          full_name: me.full_name,
          role: me.role as any,
          student_reference: me.student_reference,
        };
        setUser(uSummary);
        localStorage.setItem('food_user_summary', JSON.stringify(uSummary));
      }
    } catch (err) {
      console.warn('Food session profile load warning:', err);
      // Keep cached user if valid, or clear if unauthorized
      if (!user) {
        localStorage.removeItem('food_auth_token');
        setToken(null);
      }
    } finally {
      setIsLoading(false);
    }
  }, [user]);

  useEffect(() => {
    refreshProfile();
  }, []);

  const loginWithCredentials = async (usernameOrEmail: string, password = 'password123') => {
    setIsLoading(true);
    try {
      const resp = await foodApi.login(usernameOrEmail, password);
      setToken(resp.access_token);
      localStorage.setItem('food_auth_token', resp.access_token);
      localStorage.setItem('transit_auth_token', resp.access_token);

      const uSummary: FoodUser = {
        user_id: resp.user_id,
        email: resp.email,
        full_name: resp.full_name,
        role: resp.role as any,
        student_reference: resp.student_reference,
      };
      setUser(uSummary);
      localStorage.setItem('food_user_summary', JSON.stringify(uSummary));
    } finally {
      setIsLoading(false);
    }
  };

  const demoLogin = async (persona: 'student_alex' | 'student_maya' | 'vendor_chef' | 'admin_sarah') => {
    setIsLoading(true);
    try {
      const resp = await foodApi.demoLogin(persona);
      setToken(resp.access_token);
      localStorage.setItem('food_auth_token', resp.access_token);
      localStorage.setItem('transit_auth_token', resp.access_token);

      const uSummary: FoodUser = {
        user_id: resp.user_id,
        email: resp.email,
        full_name: resp.full_name,
        role: resp.role as any,
        student_reference: resp.student_reference,
      };
      setUser(uSummary);
      localStorage.setItem('food_user_summary', JSON.stringify(uSummary));
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('food_auth_token');
    localStorage.removeItem('food_user_summary');
    localStorage.removeItem('transit_auth_token');
  };

  return (
    <FoodAuthContext.Provider
      value={{
        token,
        user,
        role,
        isAuthenticated: !!token && !!user,
        isLoading,
        isAuthModalOpen,
        openAuthModal,
        closeAuthModal,
        loginWithCredentials,
        demoLogin,
        logout,
        refreshProfile,
      }}
    >
      {children}
      <FoodAuthModal isOpen={isAuthModalOpen} onClose={closeAuthModal} />
    </FoodAuthContext.Provider>
  );
};

export const useFoodAuth = () => {
  const context = useContext(FoodAuthContext);
  if (!context) {
    throw new Error('useFoodAuth must be used within a FoodAuthProvider');
  }
  return context;
};
