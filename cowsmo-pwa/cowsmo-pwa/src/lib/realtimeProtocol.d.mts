export type RealtimeFrameResult =
  | { kind: "ignore" }
  | { kind: "authentication-error" }
  | { kind: "authenticated" }
  | { kind: "event"; data: Record<string, unknown> };

export function realtimeSocketUrl(baseUrl: string, authenticated: boolean): string;
export function sendRealtimeAuthentication(socket: Pick<WebSocket, "send">, token: string): void;
export function readRealtimeFrame(raw: string, authenticationRequired: boolean, authenticated: boolean): RealtimeFrameResult;
export function shouldRetryAfterAuthenticationFailure(previousToken: string | null, currentToken: string | null): boolean;
