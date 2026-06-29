"use client";

import {
  QueryKey,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import React, { ReactNode, createContext, useContext } from "react";

import {
  fetchCurrentUser,
  removeAuthToken,
  setAuthToken,
} from "@/lib/api";
import { useAuthToken } from "@/hooks/use-auth-token";
import { User } from "@/types/api";

const authQueryKey = (token: string | null): QueryKey => ["auth", "me", token];

interface AuthContextType {
  user: User | null;
  loading: boolean;
  isAuthenticated: boolean;
  token: string | null;
  login: (token: string, user: User) => void;
  logout: () => void;
  checkAuth: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const token = useAuthToken();
  const queryClient = useQueryClient();

  const userQuery = useQuery({
    queryKey: authQueryKey(token),
    enabled: Boolean(token),
    queryFn: async () => {
      try {
        return await fetchCurrentUser();
      } catch (error) {
        removeAuthToken();
        throw error;
      }
    },
    retry: false,
    staleTime: 5 * 60 * 1000,
  });

  const login = (nextToken: string, userData: User) => {
    setAuthToken(nextToken);
    queryClient.setQueryData(authQueryKey(nextToken), userData);
  };

  const logout = () => {
    removeAuthToken();
    queryClient.removeQueries({ queryKey: ["auth", "me"] });
  };

  const checkAuth = async () => {
    if (!token) {
      return;
    }

    await queryClient.invalidateQueries({
      queryKey: authQueryKey(token),
    });
  };

  const value: AuthContextType = {
    user: token ? userQuery.data ?? null : null,
    loading: Boolean(token) && userQuery.isLoading,
    isAuthenticated: Boolean(token) && Boolean(userQuery.data),
    token,
    login,
    logout,
    checkAuth,
  };

  return (
    <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
  );
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
