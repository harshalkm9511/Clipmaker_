"use client";

import { useSyncExternalStore } from "react";

import { getAuthToken, subscribeToAuthToken } from "@/lib/api";

export function useAuthToken() {
  return useSyncExternalStore(subscribeToAuthToken, getAuthToken, () => null);
}
