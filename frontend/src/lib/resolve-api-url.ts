export function resolveApiUrl(queryApiUrl: string, envApiUrl?: string): string {
  if (envApiUrl) return envApiUrl;
  if (queryApiUrl) return queryApiUrl;
  if (typeof window !== "undefined") return `${window.location.origin}/api`;
  return "";
}
