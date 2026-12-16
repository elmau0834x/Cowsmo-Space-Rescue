import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import { API_URL, getApiError, tokenStore } from "../lib/api";
import {
  readRealtimeFrame,
  realtimeSocketUrl,
  sendRealtimeAuthentication,
  shouldRetryAfterAuthenticationFailure,
} from "../lib/realtimeProtocol.mjs";
import { useAuth } from "./AuthContext";

type RealtimeStatus = "connecting" | "connected" | "disconnected";
type RealtimeEvent = Record<string, unknown>;

interface RealtimeContextValue {
  status: RealtimeStatus;
  lastEvent: RealtimeEvent | null;
  subscribe: (listener: (event: RealtimeEvent) => void) => () => void;
}

const RealtimeContext = createContext<RealtimeContextValue>({
  status: "disconnected",
  lastEvent: null,
  subscribe: () => () => {},
});

export function RealtimeProvider({ children }: { children: ReactNode }) {
  const { user, reloadProfile, refreshAccount } = useAuth();
  const [status, setStatus] = useState<RealtimeStatus>("disconnected");
  const [lastEvent, setLastEvent] = useState<RealtimeEvent | null>(null);
  const [profileError, setProfileError] = useState("");
  const socketRef = useRef<WebSocket | null>(null);
  const reconnectRef = useRef<number | null>(null);
  const listenersRef = useRef(new Set<(event: RealtimeEvent) => void>());
  const subscribe = useCallback((listener: (event: RealtimeEvent) => void) => {
    listenersRef.current.add(listener);
    return () => { listenersRef.current.delete(listener); };
  }, []);

  useEffect(() => {
    if (!user) setProfileError("");
    let stopped = false;
    let ping: number | null = null;
    const syncProfile = () => {
      void reloadProfile()
        .then(() => { if (!stopped) setProfileError(""); })
        .catch((error) => { if (!stopped) setProfileError(getApiError(error)); });
    };
    const startPing = (socket: WebSocket) => {
      if (ping !== null) window.clearInterval(ping);
      ping = window.setInterval(() => {
        if (socket.readyState === WebSocket.OPEN) {
          socket.send(JSON.stringify({ type: "ping" }));
        }
      }, 25000);
    };

    const connect = async () => {
      if (stopped) return;
      setStatus("connecting");
      if (user) {
        try {
          await refreshAccount();
        } catch (error) {
          if (!stopped) {
            setStatus("disconnected");
            setProfileError(getApiError(error));
            reconnectRef.current = window.setTimeout(() => { void connect(); }, 3000);
          }
          return;
        }
      }
      if (stopped) return;
      const token = tokenStore.getAccess();
      if (user && !token) {
        setStatus("disconnected");
        setProfileError("No active session is available for real-time updates.");
        return;
      }
      const httpBase = new URL(API_URL, window.location.origin).href.replace(/\/api\/v1\/?$/, "");
      const wsBase = httpBase.replace(/^http/, "ws");
      const socket = new WebSocket(realtimeSocketUrl(wsBase, Boolean(user)));
      socketRef.current = socket;
      let authenticated = !user;
      let authenticationRejected = false;
      let authRecoveryStarted = false;

      socket.onopen = () => {
        if (user) {
          const accessToken = tokenStore.getAccess();
          if (!accessToken) {
            authenticationRejected = true;
            socket.close(1008, "Authentication unavailable");
            return;
          }
          sendRealtimeAuthentication(socket, accessToken);
          return;
        }
        setStatus("connected");
        startPing(socket);
      };
      socket.onmessage = (event) => {
        const frame = readRealtimeFrame(event.data, Boolean(user), authenticated);
        if (frame.kind === "ignore") return;
        if (frame.kind === "authenticated") {
          authenticated = true;
          setStatus("connected");
          startPing(socket);
          syncProfile();
          return;
        }
        if (frame.kind === "authentication-error") {
          authenticationRejected = true;
          setStatus("disconnected");
          socket.close(1008, "Authentication rejected");
          if (authRecoveryStarted) return;
          authRecoveryStarted = true;
          const previousToken = tokenStore.getAccess();
          void refreshAccount()
            .then(() => {
              if (stopped) return;
              const currentToken = tokenStore.getAccess();
              if (shouldRetryAfterAuthenticationFailure(previousToken, currentToken)) {
                setProfileError("");
                void connect();
              } else {
                setProfileError("Real-time authentication was rejected. Automatic reconnection was stopped.");
              }
            })
            .catch((error) => { if (!stopped) setProfileError(getApiError(error)); });
          return;
        }
        const data = frame.data as RealtimeEvent;
        setLastEvent(data);
        listenersRef.current.forEach((listener) => listener(data));
        const notification = data.notification as Record<string, unknown> | undefined;
        const activity = data.activity as Record<string, unknown> | undefined;
        if (user && ((data.type === "data.changed" && data.resource === "profile") ||
          (data.type === "notification.created" && notification?.type === "reputation") ||
          (data.type === "activity.created" && activity?.action === "reputation_changed"))) {
          syncProfile();
        }
        if (user && data.type === "data.changed" && data.resource === "account") {
          void refreshAccount().catch((error) => { if (!stopped) setProfileError(getApiError(error)); });
        }
      };
      socket.onclose = () => {
        if (ping !== null) window.clearInterval(ping);
        ping = null;
        if (stopped || socketRef.current !== socket) return;
        setStatus("disconnected");
        if (!authenticationRejected) {
          reconnectRef.current = window.setTimeout(() => { void connect(); }, 3000);
        }
      };
      socket.onerror = () => socket.close();
    };

    void connect();
    return () => {
      stopped = true;
      if (ping !== null) window.clearInterval(ping);
      if (reconnectRef.current !== null) window.clearTimeout(reconnectRef.current);
      socketRef.current?.close();
      socketRef.current = null;
    };
  }, [user]);

  const value = useMemo(() => ({ status, lastEvent, subscribe }), [status, lastEvent, subscribe]);
  return <RealtimeContext.Provider value={value}>{profileError && <p role="alert">{profileError}</p>}{children}</RealtimeContext.Provider>;
}

export function useRealtime() {
  return useContext(RealtimeContext);
}

export function useRealtimeRevision(resources: string) {
  const { status, subscribe } = useRealtime();
  const [revision, setRevision] = useState(0);
  useEffect(() => subscribe((event) => {
    const requested = resources.split(",");
    if ((event.type === "data.changed" && typeof event.resource === "string" && requested.includes(event.resource)) ||
      (event.type === "notification.created" && requested.includes("notifications")) ||
      (event.type === "activity.created" && requested.includes("activity"))) {
      setRevision((value) => value + 1);
    }
  }), [resources, subscribe]);
  useEffect(() => {
    if (status === "connected") setRevision((value) => value + 1);
  }, [status]);
  return revision;
}
