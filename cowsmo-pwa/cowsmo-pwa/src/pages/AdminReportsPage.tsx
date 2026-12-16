import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Check, Megaphone, RefreshCw, ShieldAlert } from "lucide-react";
import { api, getApiError } from "../lib/api";
import { Button, Card, Empty, Field, Loading, Notice, PageTitle, TextAreaField } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";
import { localeFor } from "../lib/i18n";
import { useRealtimeRevision } from "../context/RealtimeContext";
import "./AdminReportsPage.css";

type ReportStatus = "pending" | "reviewing" | "approved" | "rejected";
type StatusFilter = "" | ReportStatus;

interface SocialReport {
  id: string;
  reporter_id: string;
  reporter_name: string;
  reporter_username: string;
  reported_user_id: string;
  reported_name: string;
  reported_username: string;
  target_type: "post" | "profile";
  post_id?: string;
  post_category?: string;
  reason: string;
  status: ReportStatus;
  created_at: string;
  resolution_note?: string;
  reported_user_points_change: number;
  reporter_points_change: number;
  can_resolve: boolean;
  resolution?: {
    status?: "approved" | "rejected";
    resolution_note?: string;
    reported_user_points_change?: number;
    reporter_points_change?: number;
  };
}

interface ReportsResponse {
  items: SocialReport[];
  total: number;
}

interface ReviewForm {
  status: "approved" | "rejected";
  reported_user_points_change: string;
  reporter_points_change: string;
  resolution_note: string;
}

const statusLabels: Record<ReportStatus, string> = {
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

const emptyReview: ReviewForm = {
  status: "approved",
  reported_user_points_change: "0",
  reporter_points_change: "0",
  resolution_note: "",
};

export function AdminReportsPage() {
  const revision = useRealtimeRevision("admin.reports");
  const [filter, setFilter] = useState<StatusFilter>("pending");
  const [reports, setReports] = useState<SocialReport[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [reloadKey, setReloadKey] = useState(0);
  const [editingId, setEditingId] = useState("");
  const [review, setReview] = useState<ReviewForm>(emptyReview);
  const [savingReport, setSavingReport] = useState(false);
  const [announcement, setAnnouncement] = useState({ title: "", message: "" });
  const [sendingAnnouncement, setSendingAnnouncement] = useState(false);
  const [announcementResult, setAnnouncementResult] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (editingId) return;
    let active = true;
    setLoading(true);
    setError("");
    api.get<ReportsResponse>("/admin/social/reports", {
      params: { status: filter || undefined, limit: 100 },
    })
      .then(({ data }) => {
        if (!active) return;
        setReports(data.items);
        setTotal(data.total);
      })
      .catch((cause) => { if (active) setError(getApiError(cause)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [filter, reloadKey, revision, editingId]);

  const beginReview = (report: SocialReport) => {
    setEditingId(report.id);
    setReview({
      status: report.resolution?.status || "approved",
      reported_user_points_change: String(report.resolution?.reported_user_points_change ?? 0),
      reporter_points_change: String(report.resolution?.reporter_points_change ?? 0),
      resolution_note: report.resolution?.resolution_note || "",
    });
    setError("");
    setMessage("");
  };

  const submitReview = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!editingId) return;
    setError("");
    setMessage("");
    setSavingReport(true);
    try {
      await api.patch(`/admin/social/reports/${encodeURIComponent(editingId)}/resolve`, {
        status: review.status,
        reported_user_points_change: Number(review.reported_user_points_change),
        reporter_points_change: Number(review.reporter_points_change),
        resolution_note: review.resolution_note,
      });
      setMessage("Reporte resuelto y ajustes de confianza registrados.");
      setEditingId("");
      setReview(emptyReview);
      setReloadKey((key) => key + 1);
    } catch (cause) {
      setError(getApiError(cause));
    } finally {
      setSavingReport(false);
    }
  };

  const submitAnnouncement = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setMessage("");
    setAnnouncementResult("");
    setSendingAnnouncement(true);
    try {
      const { data } = await api.post<{ recipients: number }>("/admin/notifications", announcement);
      setAnnouncementResult(`Aviso enviado a ${data.recipients} usuarios.`);
      setAnnouncement({ title: "", message: "" });
    } catch (cause) {
      setError(getApiError(cause));
    } finally {
      setSendingAnnouncement(false);
    }
  };

  return <TranslateTree><div className="admin-reports-page">
    <PageTitle
      eyebrow="ADMINISTRACIÓN · SOCIAL"
      title="Reportes y avisos"
      description="Revisa reportes de contenido o perfiles, aplica ajustes de confianza y envía avisos generales."
      action={<Button type="button" variant="secondary" onClick={() => setReloadKey((key) => key + 1)}><RefreshCw size={15}/>Actualizar</Button>}
    />
    {error && <Notice type="error">{error}</Notice>}
    {message && <Notice type="success">{message}</Notice>}

    <Card variant="featured" className="admin-announcement-card">
      <div className="admin-reports-heading"><span className="quick-icon blue"><Megaphone size={18}/></span><div><h2>Aviso general</h2><p>El aviso se enviará a las cuentas activas, aunque tengan desactivadas las notificaciones.</p></div></div>
      <form className="admin-announcement-form" onSubmit={(event) => void submitAnnouncement(event)}>
        <Field label="Título" value={announcement.title} onChange={(event) => setAnnouncement((current) => ({ ...current, title: event.target.value }))} minLength={3} maxLength={120} required/>
        <TextAreaField label="Mensaje" rows={3} value={announcement.message} onChange={(event) => setAnnouncement((current) => ({ ...current, message: event.target.value }))} maxLength={1000} required/>
        {announcementResult && <Notice type="success">{announcementResult}</Notice>}
        <Button type="submit" disabled={sendingAnnouncement}><Megaphone size={15}/>{sendingAnnouncement ? "Enviando..." : "Enviar aviso"}</Button>
      </form>
    </Card>

    <section className="admin-report-section">
      <div className="admin-report-list-heading">
        <div><span className="eyebrow">MODERACIÓN DE LA COMUNIDAD</span><h2>Reportes recibidos <span>{total}</span></h2></div>
        <label className="admin-report-filter"><span>Estado</span><select value={filter} onChange={(event) => setFilter(event.target.value as StatusFilter)}><option value="">Todos</option><option value="pending">Pendiente</option><option value="reviewing">En revisión</option><option value="approved">Aprobado</option><option value="rejected">No aprobado</option></select></label>
      </div>
      {loading ? <Loading label="Cargando reportes..."/> : reports.length === 0
        ? <Empty title="No hay reportes en este estado" text="Los reportes enviados por la comunidad aparecerán aquí."/>
        : <div className="admin-report-list">{reports.map((report) => <Card className="admin-report-card" key={report.id}>
          <div className="admin-report-topline">
            <span className={`admin-report-status ${report.status}`}>{statusLabels[report.status]}</span>
            <time data-no-translate>{formatDate(report.created_at)}</time>
          </div>
          <div className="admin-report-users" data-no-translate>
            <div><small>Reportado</small><b>{report.reported_name}</b><span>@{report.reported_username}</span></div>
            <div><small>Reportante</small><b>{report.reporter_name}</b><span>@{report.reporter_username}</span></div>
          </div>
          <p className="admin-report-target" data-no-translate><ShieldAlert size={14}/>{report.target_type === "post" ? `Publicación: ${report.post_category || report.post_id || "sin título"}` : "Perfil de usuario"}</p>
          <p className="admin-report-reason" data-no-translate>{report.reason}</p>
          {report.resolution_note && <p className="admin-report-resolution-note" data-no-translate><b>Resolución anterior:</b> {report.resolution_note}</p>}
          {editingId === report.id ? <form className="admin-report-review-form" onSubmit={(event) => void submitReview(event)}>
            <label className="admin-report-control"><span>Resolución</span><select value={review.status} onChange={(event) => setReview((current) => ({ ...current, status: event.target.value as ReviewForm["status"] }))}><option value="approved">Aprobar reporte</option><option value="rejected">No aprobar reporte</option></select></label>
            <div className="admin-report-points-row">
              <Field label="Ajuste al reportado (-120 a 120)" type="number" min={-120} max={120} step={1} value={review.reported_user_points_change} onChange={(event) => setReview((current) => ({ ...current, reported_user_points_change: event.target.value }))} required/>
              <Field label="Ajuste al reportante (-120 a 120)" type="number" min={-120} max={120} step={1} value={review.reporter_points_change} onChange={(event) => setReview((current) => ({ ...current, reporter_points_change: event.target.value }))} required/>
            </div>
            <TextAreaField label="Nota de resolución (opcional)" rows={2} maxLength={500} value={review.resolution_note} onChange={(event) => setReview((current) => ({ ...current, resolution_note: event.target.value }))}/>
            <div className="admin-report-actions"><Button type="button" variant="ghost" onClick={() => setEditingId("")}>Cancelar</Button><Button type="submit" disabled={savingReport}><Check size={15}/>{savingReport ? "Resolviendo..." : "Guardar resolución"}</Button></div>
          </form> : report.can_resolve
            ? <Button type="button" variant="secondary" onClick={() => beginReview(report)}>{report.status === "reviewing" ? "Continuar revisión" : "Revisar reporte"}</Button>
            : <small className="admin-report-locked">En revisión por otro administrador.</small>}
        </Card>)}</div>}
    </section>
  </div></TranslateTree>;
}
