# Reference — ApiClient + error normalization + domain parser + auth store

Complete modules: they compile in strict mode and were run together against a FastAPI service built from
the reference of `python-rest-api`. Only the domain names in `wallet.ts` are an example.

## errors.ts — typed taxonomy

Add one entry per backend code the UI branches on; every other code stays readable on `err.raw`.

```ts
export enum ErrorCodes {
  INSUFFICIENT_BALANCE = 'INSUFFICIENT_BALANCE',
  COOLDOWN_ACTIVE = 'COOLDOWN_ACTIVE',
  TARGET_OFFLINE = 'TARGET_OFFLINE',
  LIMIT_REACHED = 'LIMIT_REACHED',
  NOT_PERMITTED = 'NOT_PERMITTED',    // 403 — authenticated, not allowed; NEVER logs out
  ACTION_DISABLED = 'ACTION_DISABLED',
  VALIDATION_ERROR = 'VALIDATION_ERROR',  // 422 — per-field messages in `fields`
  UNAUTHORIZED = 'UNAUTHORIZED',      // 401 refresh could not recover
  NETWORK = 'NETWORK',                // no response: timeout/offline
  CANCELED = 'CANCELED',              // aborted by the app itself (unmount): never shown
  UNKNOWN = 'UNKNOWN',
}

interface ApiExceptionInit {
  code: ErrorCodes;
  message: string;
  status?: number;
  raw?: unknown;                      // raw backend payload — feature code may read raw.code
  fields?: Record<string, string>;    // from the 422 `details`: { 'email': 'Field required' }
}

export class ApiException extends Error {
  readonly code: ErrorCodes;
  readonly status?: number;
  readonly raw?: unknown;
  readonly fields?: Record<string, string>;

  constructor({ code, message, status, raw, fields }: ApiExceptionInit) {
    super(message);
    this.name = 'ApiException';
    this.code = code;
    this.status = status;
    this.raw = raw;
    this.fields = fields;
  }
}

export const isApiException = (e: unknown): e is ApiException => e instanceof ApiException;
```

## normalize.ts — one funnel

```ts
import { isAxiosError, isCancel } from 'axios';
import { ApiException, ErrorCodes, isApiException } from './errors';

const KNOWN = new Set<string>(Object.values(ErrorCodes));
const BY_STATUS: Record<number, ErrorCodes> = {
  401: ErrorCodes.UNAUTHORIZED,
  403: ErrorCodes.NOT_PERMITTED,
};

/** The backend sends [{ field: 'body.email', message, type }]; forms want { email: message }. */
function fieldMessages(details: unknown): Record<string, string> | undefined {
  if (!Array.isArray(details)) return undefined;
  return Object.fromEntries(details
    .filter((d) => typeof d?.field === 'string' && typeof d?.message === 'string')
    .map((d) => [d.field.replace(/^(body|query|path)\./, ''), d.message]));
}

export function normalizeError(error: unknown): ApiException {
  if (isApiException(error)) return error;               // idempotent
  if (isCancel(error)) return new ApiException({ code: ErrorCodes.CANCELED, message: 'Canceled.' });
  if (!isAxiosError(error)) {
    return new ApiException({ code: ErrorCodes.UNKNOWN, message: 'Unexpected error.', raw: error });
  }
  if (!error.response) {
    const timedOut = error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT';
    return new ApiException({
      code: ErrorCodes.NETWORK,
      message: timedOut ? 'The server took too long to answer.' : 'No connection to the server.',
    });
  }
  const { status, data } = error.response;
  // A proxy or gateway answers with HTML or nothing: read the envelope only when there is one.
  const body = (typeof data === 'object' && data !== null ? data : {}) as Record<string, unknown>;
  const code = typeof body.code === 'string' && KNOWN.has(body.code)
    ? (body.code as ErrorCodes)
    : BY_STATUS[status] ?? ErrorCodes.UNKNOWN;
  const text = body.message ?? body.detail;
  return new ApiException({
    code, status, raw: data, fields: fieldMessages(body.details),
    message: typeof text === 'string' ? text : 'Request failed.',
  });
}
```

## client.ts — the interceptor contract

```ts
import axios, { isAxiosError } from 'axios';
import type { AxiosInstance, AxiosRequestConfig, InternalAxiosRequestConfig } from 'axios';
import { ApiException, ErrorCodes } from './errors';
import { normalizeError } from './normalize';

declare module 'axios' {
  interface AxiosRequestConfig {
    skipAuth?: boolean;                       // login/refresh routes: no token, no retry loop
    _retried?: boolean;
  }
}

export interface AuthHandlers {
  getAccessToken: () => string | null;
  onUnauthorized: () => void;
  refresh?: () => Promise<string | null>;     // absent ⇒ 401 logs out immediately
}

export class ApiClient {
  private readonly instance: AxiosInstance;
  private handlers: AuthHandlers | null = null;
  private refreshInFlight: Promise<string | null> | null = null;

  constructor(config: { baseURL: string; timeout?: number }) {
    this.instance = axios.create({ timeout: 15_000, ...config });
    this.instance.interceptors.request.use((cfg) => this.injectToken(cfg));
    this.instance.interceptors.response.use((res) => res, (err) => this.handleResponseError(err));
  }

  setAuthHandlers(h: AuthHandlers): void { this.handlers = h; }   // breaks api⇄auth cycle

  private injectToken(cfg: InternalAxiosRequestConfig): InternalAxiosRequestConfig {
    // A retry already carries the refreshed token; do not overwrite it with the stored one.
    const token = cfg.skipAuth || cfg._retried ? null : this.handlers?.getAccessToken();
    if (token) cfg.headers.set('Authorization', `Bearer ${token}`);
    return cfg;
  }

  private async handleResponseError(error: unknown): Promise<unknown> {
    const original = isAxiosError(error) ? error.config : undefined;
    const status = isAxiosError(error) ? error.response?.status : undefined;
    // 403 takes this exit too: forbidden ≠ logged out. So does a failed login (skipAuth).
    if (status !== 401 || !original || original.skipAuth) throw normalizeError(error);

    if (!original._retried) {
      const newToken = await this.runRefresh();                 // single-flight
      if (newToken) {
        original._retried = true;                               // retry exactly once
        original.headers.set('Authorization', `Bearer ${newToken}`);
        return this.instance.request(original);                 // its errors pass through here again
      }
    }
    this.handlers?.onUnauthorized();                            // session dead
    throw new ApiException({ code: ErrorCodes.UNAUTHORIZED, status, message: 'Session expired.' });
  }

  /** Concurrent 401s await the SAME refresh promise — no stampede. */
  private runRefresh(): Promise<string | null> {
    if (!this.handlers?.refresh) return Promise.resolve(null);
    this.refreshInFlight ??= this.handlers.refresh()
      .catch(() => null)
      .finally(() => { this.refreshInFlight = null; });
    return this.refreshInFlight;
  }

  // The envelope is NOT unwrapped here: domain parsers do it.
  async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    return (await this.instance.get<T>(url, config)).data;
  }
  async post<T>(url: string, body?: unknown, config?: AxiosRequestConfig): Promise<T> {
    return (await this.instance.post<T>(url, body, config)).data;
  }
  // put/patch identical to post, delete identical to get
}

export const createApiClient = (config: { baseURL: string; timeout?: number }) => new ApiClient(config);
```

## wallet.ts — one domain parser

The parser owns the wire shape: envelope and snake_case in, camelCase out. The backend leaves `data` out
when there is none, so an endpoint without a payload uses `envelope(z.undefined())`.

```ts
import { z } from 'zod';

const envelope = <T extends z.ZodType>(data: T) =>
  z.object({ status: z.literal('success'), code: z.string(), message: z.string(), data });

const walletResponse = envelope(
  z.object({ user_id: z.number().int(), balance_cents: z.number().int(), updated_at: z.iso.datetime({ offset: true }) }),
).transform(({ data }) => ({
  userId: data.user_id,
  balanceCents: data.balance_cents,
  updatedAt: new Date(data.updated_at),
}));

export type Wallet = z.infer<typeof walletResponse>;
export const parseWallet = (body: unknown): Wallet => walletResponse.parse(body);   // throws on drift
```

## createAuthStore.ts

```ts
import { createJSONStorage, persist } from 'zustand/middleware';
import type { StateStorage } from 'zustand/middleware';
import { createStore } from 'zustand/vanilla';

export interface Tokens { access: string; refresh: string | null }

export interface AuthState<User> {
  tokens: Tokens | null;
  user: User | null;
  isAuthenticated: boolean;
  setSession: (tokens: Tokens, user: User) => void;
  setTokens: (tokens: Tokens) => void;       // what `refresh` calls: the user does not change
  clear: () => void;
}

/** Probe with a real write: in some private modes localStorage exists and setItem throws. */
function safeStorage(): StateStorage {
  try {
    localStorage.setItem('__probe__', '1');
    localStorage.removeItem('__probe__');
    return localStorage;
  } catch {
    const memory = new Map<string, string>();
    return {
      getItem: (key) => memory.get(key) ?? null,
      setItem: (key, value) => { memory.set(key, value); },
      removeItem: (key) => { memory.delete(key); },
    };
  }
}

export function createAuthStore<User>({ persistKey }: { persistKey: string }) {
  return createStore<AuthState<User>>()(
    persist(
      (set) => ({
        tokens: null, user: null, isAuthenticated: false,
        setSession: (tokens, user) => set({ tokens, user, isAuthenticated: true }),
        setTokens: (tokens) => set({ tokens }),
        clear: () => set({ tokens: null, user: null, isAuthenticated: false }),
      }),
      {
        name: persistKey,
        storage: createJSONStorage(safeStorage),
        partialize: (s) => ({ tokens: s.tokens }),   // ONLY tokens persist — user re-derived at boot
      },
    ),
  );
}
```

Wiring, once per app. `refresh` stores the new tokens before it returns, and goes out with `skipAuth`:

```ts
// excerpt — `api`, `auth` and `parseTokens` are the app's own client, store and parser
api.setAuthHandlers({
  getAccessToken: () => auth.getState().tokens?.access ?? null,
  onUnauthorized: () => auth.getState().clear(),
  refresh: async () => {
    const refresh_token = auth.getState().tokens?.refresh;
    if (!refresh_token) return null;
    const tokens = parseTokens(await api.post('/auth/refresh', { refresh_token }, { skipAuth: true }));
    auth.getState().setTokens(tokens);
    return tokens.access;
  },
});
```

Boot gate (per app): tokens-but-no-user → `GET /auth/me` → `setSession`, else `clear()`; a `cancelled` flag
guards the StrictMode double-mount.

## dedupKey.ts — nonce for paid mutations

```ts
export const createDedupKey = (): string =>
  typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(36).slice(2)}`;   // non-secure context (LAN/IP)
```

Create the key when the user confirms, outside the mutation function, and send it as `dedup_key`: a key
created inside it changes on every retry, and the backend sees two purchases.
