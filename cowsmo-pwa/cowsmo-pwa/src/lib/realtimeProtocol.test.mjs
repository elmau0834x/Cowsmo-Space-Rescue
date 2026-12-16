import assert from "node:assert/strict";
import test from "node:test";

import {
  readRealtimeFrame,
  realtimeSocketUrl,
  sendRealtimeAuthentication,
  shouldRetryAfterAuthenticationFailure,
} from "./realtimeProtocol.mjs";

test("private and public socket URLs never contain authentication tokens", () => {
  assert.equal(realtimeSocketUrl("wss://cowsmo.example", true), "wss://cowsmo.example/ws");
  assert.equal(realtimeSocketUrl("wss://cowsmo.example", false), "wss://cowsmo.example/ws/public");
});

test("authentication is sent as the first application message", () => {
  const sent = [];
  sendRealtimeAuthentication({ send: (message) => sent.push(message) }, "access-token-value");
  assert.deepEqual(sent.map((message) => JSON.parse(message)), [
    { type: "authenticate", token: "access-token-value" },
  ]);
});

test("private events are ignored until the server confirms authentication", () => {
  assert.deepEqual(
    readRealtimeFrame(JSON.stringify({ type: "data.changed", resource: "profile" }), true, false),
    { kind: "ignore" },
  );
  assert.deepEqual(
    readRealtimeFrame(JSON.stringify({ type: "authenticated", role: "user" }), true, false),
    { kind: "authenticated" },
  );
  assert.deepEqual(
    readRealtimeFrame(JSON.stringify({ type: "data.changed", resource: "profile" }), true, true),
    { kind: "event", data: { type: "data.changed", resource: "profile" } },
  );
  assert.deepEqual(
    readRealtimeFrame(JSON.stringify({ type: "public.test" }), false, true),
    { kind: "event", data: { type: "public.test" } },
  );
});

test("authentication failure is surfaced and retries require a rotated token", () => {
  assert.deepEqual(
    readRealtimeFrame(JSON.stringify({ type: "auth.error", message: "Authentication rejected" }), true, false),
    { kind: "authentication-error" },
  );
  assert.equal(shouldRetryAfterAuthenticationFailure("same-token", "same-token"), false);
  assert.equal(shouldRetryAfterAuthenticationFailure("old-token", "new-token"), true);
  assert.equal(shouldRetryAfterAuthenticationFailure("old-token", null), false);
});
