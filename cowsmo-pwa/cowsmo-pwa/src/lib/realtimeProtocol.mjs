export function realtimeSocketUrl(baseUrl, authenticated) {
  return new URL(authenticated ? "/ws" : "/ws/public", baseUrl).href;
}

export function sendRealtimeAuthentication(socket, token) {
  socket.send(JSON.stringify({ type: "authenticate", token }));
}

export function readRealtimeFrame(raw, authenticationRequired, authenticated) {
  let data;
  try {
    data = JSON.parse(raw);
  } catch {
    return { kind: "ignore" };
  }

  if (!data || typeof data !== "object" || Array.isArray(data)) {
    return { kind: "ignore" };
  }
  if (data.type === "auth.error") {
    return { kind: "authentication-error" };
  }
  if (authenticationRequired && !authenticated) {
    return data.type === "authenticated"
      ? { kind: "authenticated" }
      : { kind: "ignore" };
  }
  if (authenticationRequired && data.type === "authenticated") {
    return { kind: "ignore" };
  }
  return { kind: "event", data };
}

export function shouldRetryAfterAuthenticationFailure(previousToken, currentToken) {
  return Boolean(currentToken && currentToken !== previousToken);
}
