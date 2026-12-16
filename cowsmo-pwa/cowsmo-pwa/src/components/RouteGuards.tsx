import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { Loading } from "./UI";
import type { Role } from "../types";

export function RequireAuth() {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <Loading label="Preparando tu expedición..." />;
  return user ? <Outlet/> : <Navigate to="/login" replace state={{ from: location.pathname }} />;
}
export function GuestOnly() {
  const { user, loading } = useAuth();
  if (loading) return <Loading/>;
  return user ? <Navigate to={user.role === "admin" ? "/admin" : "/home"} replace/> : <Outlet/>;
}
export function RequireRole({ role, redirectTo }: { role: Role; redirectTo: string }) {
  const { user, loading } = useAuth();
  if (loading) return <Loading/>;
  if (!user) return <Navigate to="/login" replace/>;
  return user.role === role ? <Outlet/> : <Navigate to={redirectTo} replace/>;
}
