import * as SecureStore from "expo-secure-store";

const ACCESS_KEY = "citas.access";
const REFRESH_KEY = "citas.refresh";

export async function saveTokens(access: string, refresh: string) {
  await SecureStore.setItemAsync(ACCESS_KEY, access);
  await SecureStore.setItemAsync(REFRESH_KEY, refresh);
}

export async function readAccessToken() {
  return SecureStore.getItemAsync(ACCESS_KEY);
}

export async function readRefreshToken() {
  return SecureStore.getItemAsync(REFRESH_KEY);
}

export async function clearTokens() {
  await SecureStore.deleteItemAsync(ACCESS_KEY);
  await SecureStore.deleteItemAsync(REFRESH_KEY);
}
