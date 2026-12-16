import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { ArrowDown, ArrowUp, RefreshCw, Search } from "lucide-react";
import { api, getApiError } from "../lib/api";
import { Button, Card, Empty, Loading, Notice, PageTitle } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";
import { localeFor } from "../lib/i18n";
import { useRealtimeRevision } from "../context/RealtimeContext";
import "./AdminConductLogPage.css";

type ConductDirection = "" | "increase" | "decrease";

interface ConductEntry {
  id: string;
  user_id: string;
  username: string;
  display_name: string;
  change: number;
  requested_change: number;
  points_before: number | null;
  points_after: number | null;
  event_type: "increase" | "decrease";
  reason: string;
  reference_type: string;
  reference_id: string;
  status: "pending" | "applied";
  created_at: string;
}

interface ConductLogResponse {
  items: ConductEntry[];
  total: number;
}

function formatDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Fecha no disponible"
    : date.toLocaleString(localeFor(document.documentElement.lang==="en"?"en":"es"), { dateStyle: "medium", timeStyle: "short" });
}

export function AdminConductLogPage() {
  const revision = useRealtimeRevision("admin.conduct");
  const [direction, setDirection] = useState<ConductDirection>("");
  const [userSearch, setUserSearch] = useState("");
  const [appliedUserId, setAppliedUserId] = useState("");
  const [entries, setEntries] = useState<ConductEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    api.get<ConductLogResponse>("/admin/social/conduct-log", {
      params: {
        direction: direction || undefined,
        user_id: appliedUserId || undefined,
        limit: 100,
      },
    })
      .then(({ data }) => {
        if (!active) return;
        setEntries(data.items);
        setTotal(data.total);
      })
      .catch((cause) => { if (active) setError(getApiError(cause)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [direction, appliedUserId, reloadKey, revision]);

  const submitUserSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setAppliedUserId(userSearch.trim());
  };

  return <TranslateTree><div className="admin-conduct-page">
    <PageTitle
      eyebrow="ADMINISTRACIÓN · SOCIAL"
      title="Registro de convivencia"
      description="Consulta los aumentos y disminuciones de puntos de confianza de cada usuario."
      action={<Button type="button" variant="secondary" onClick={() => setReloadKey((key) => key + 1)}><RefreshCw size={15}/>Actualizar</Button>}
    />
    <Card variant="featured" className="admin-conduct-filters">
      <label className="admin-conduct-filter">
        <span>Tipo de movimiento</span>
        <select value={direction} onChange={(event) => setDirection(event.target.value as ConductDirection)}>
          <option value="">Todos los movimientos</option>
          <option value="increase">Aumentos</option>
          <option value="decrease">Disminuciones</option>
        </select>
      </label>
      <form className="admin-conduct-search" onSubmit={submitUserSearch}>
        <label htmlFor="conduct-user-id">Filtrar por ID de usuario</label>
        <div><input id="conduct-user-id" value={userSearch} onChange={(event) => setUserSearch(event.target.value)} placeholder="ID del usuario"/><Button type="submit" variant="secondary" aria-label="Buscar usuario"><Search size={15}/>Buscar</Button></div>
      </form>
      {appliedUserId && <Button type="button" variant="ghost" onClick={() => { setUserSearch(""); setAppliedUserId(""); }}>Quitar filtro de usuario</Button>}
    </Card>
    <div className="admin-conduct-results-heading"><span className="eyebrow">MOVIMIENTOS REGISTRADOS</span><b>{total}</b></div>
    {error && <Notice type="error">{error}</Notice>}
    {loading ? <Loading label="Cargando registro de convivencia..."/> : entries.length === 0
      ? <Empty title="No hay movimientos registrados" text="Los cambios futuros de puntos de confianza aparecerán aquí con su motivo y fecha."/>
      : <div className="admin-conduct-list">{entries.map((entry) => <Card className="admin-conduct-entry" key={entry.id}>
        <div className="admin-conduct-entry-heading">
          <span className={`admin-conduct-change ${entry.change > 0 ? "increase" : entry.change < 0 ? "decrease" : "unchanged"}`}>
            {entry.change > 0 ? <ArrowUp size={16}/> : entry.change < 0 ? <ArrowDown size={16}/> : null}
            {entry.change > 0 ? `+${entry.change}` : entry.change}
          </span>
          <div className="admin-conduct-user" data-no-translate><b>{entry.display_name}</b><small>@{entry.username} · {entry.user_id}</small></div>
          <time dateTime={entry.created_at} data-no-translate>{formatDate(entry.created_at)}</time>
        </div>
        <p data-no-translate>{entry.reason}</p>
        <div className="admin-conduct-entry-footer">
          <span>{entry.points_before ?? "—"} → {entry.points_after ?? "Pendiente"} puntos</span>
          <span>{entry.status === "applied" ? "Registrado" : "Pendiente de aplicar"}</span>
          {entry.reference_type && <small data-no-translate>{entry.reference_type}{entry.reference_id ? ` · ${entry.reference_id}` : ""}</small>}
        </div>
      </Card>)}</div>}
    {total > entries.length && <p className="admin-conduct-pagination-note">Mostrando los 100 movimientos más recientes de <span data-no-translate>{total}</span>.</p>}
  </div></TranslateTree>;
}
