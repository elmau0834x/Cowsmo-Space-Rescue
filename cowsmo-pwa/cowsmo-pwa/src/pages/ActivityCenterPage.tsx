import { useEffect, useState } from "react";
import { Bell, Clock3, History, RefreshCw, ShieldAlert } from "lucide-react";
import { api, getApiError } from "../lib/api";
import { useRealtime, useRealtimeRevision } from "../context/RealtimeContext";
import { Button, Card, Empty, Loading, Notice, PageTitle } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";
import { localeFor } from "../lib/i18n";
import "./ActivityCenterPage.css";

type ActivityKind = "activity" | "notification" | "report";
type ReportStatus = "pending" | "reviewing" | "approved" | "rejected";

interface ActivityCenterItem {
  id: string;
  kind: ActivityKind;
  title: string;
  description?: string;
  created_at: string;
  read?: boolean;
  status?: ReportStatus;
  target_type?: "post" | "profile";
}

interface ActivityCenterResponse {
  items: ActivityCenterItem[];
  total: number;
}

const reportStatusLabel: Record<ReportStatus, string> = {
  pending: "Pendiente",
  reviewing: "En revisión",
  approved: "Aprobado",
  rejected: "No aprobado",
};

function formatDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Fecha no disponible"
    : date.toLocaleString(localeFor(document.documentElement.lang==="en"?"en":"es"), { dateStyle: "medium", timeStyle: "short" });
}

export function ActivityCenterPage() {
  const [data, setData] = useState<ActivityCenterResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);
  const { status } = useRealtime();
  const revision = useRealtimeRevision("activity,notifications");

  useEffect(() => {
    if (status === "connected") return;
    const interval = window.setInterval(() => setReloadKey((key) => key + 1), 30000);
    return () => window.clearInterval(interval);
  }, [status]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    api.get<ActivityCenterResponse>("/activity-center", { params: { limit: 100 } })
      .then(({ data: response }) => { if (active) setData(response); })
      .catch((cause) => { if (active) setError(getApiError(cause)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [reloadKey, revision]);

  const markRead = async (id: string) => {
    setActionError("");
    try {
      await api.patch(`/notifications/${encodeURIComponent(id)}/read`);
      setData((current) => current && ({
        ...current,
        items: current.items.map((item) => item.id === id ? { ...item, read: true } : item),
      }));
    } catch (cause) {
      setActionError(getApiError(cause));
    }
  };

  return <TranslateTree><div className="activity-center-page">
    <PageTitle
      eyebrow="CUENTA · COMUNIDAD"
      title="Actividad y notificaciones"
      description="Un solo lugar para tus avisos, reportes enviados y el historial de acciones de tu cuenta."
      action={<Button type="button" variant="secondary" onClick={() => setReloadKey((key) => key + 1)}><RefreshCw size={15}/>Actualizar</Button>}
    />
    {actionError && <Notice type="error">{actionError}</Notice>}
    {error && <Notice type="error">{error}</Notice>}
    {loading ? <Loading label="Cargando actividad y notificaciones..."/> : (data?.items.length || 0) === 0
      ? <Empty title="Aún no hay actividad" text="Tus notificaciones, reportes y acciones aparecerán aquí."/>
      : <div className="activity-center-list">{data!.items.map((item) => {
        const Icon = item.kind === "notification" ? Bell : item.kind === "report" ? ShieldAlert : History;
        const status = item.kind === "report" && item.status ? reportStatusLabel[item.status] : "";
        return <Card className={`activity-center-item ${item.read ? "read" : ""}`} key={`${item.kind}-${item.id}`}>
          <div className={`activity-center-icon ${item.kind}`}><Icon size={18}/></div>
          <div className="activity-center-copy">
            <div className="activity-center-heading">
              <b data-no-translate>{item.title || "Actualización de Cowsmo"}</b>
              <span className={`activity-center-kind ${item.kind}`}>{item.kind === "notification" ? "Notificación" : item.kind === "report" ? "Reporte enviado" : "Actividad"}</span>
              {status && <span className={`activity-center-status ${item.status}`}>{status}</span>}
            </div>
            {item.description && <p data-no-translate>{item.description}</p>}
            <small><Clock3 size={13}/><span data-no-translate>{formatDate(item.created_at)}</span>{item.target_type ? ` · ${item.target_type === "post" ? "Publicación" : "Perfil"}` : ""}</small>
          </div>
          {item.kind === "notification" && !item.read && <Button type="button" variant="secondary" onClick={() => void markRead(item.id)}>Marcar leída</Button>}
        </Card>;
      })}</div>}
  </div></TranslateTree>;
}
