let token: string | null = typeof window !== "undefined" ? localStorage.getItem("lo_token") : null;
const listeners = new Set<(t: string | null) => void>();

export function getToken() {
  return token;
}

export function setToken(t: string | null) {
  token = t;
  if (t === null) localStorage.removeItem("lo_token");
  else localStorage.setItem("lo_token", t);
  listeners.forEach((fn) => fn(t));
}

export function subscribe(fn: (t: string | null) => void) {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}

export function isAuthenticated() {
  return !!token;
}
