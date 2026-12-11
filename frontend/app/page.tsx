"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { apiRequest } from "@/lib/api";
import { clearSession, getSession } from "@/lib/auth";

type Sermon = {
  id: string;
  title: string;
  preacher_name: string | null;
  sermon_date: string | null;
  primary_scripture: string | null;
  description: string | null;
  status: "draft" | "uploaded" | "transcribing" | "transcribed" | "generating" | "ready_for_review" | "approved" | "failed";
  created_at: string;
};

const statusLabels: Record<Sermon["status"], string> = {
  draft: "Draft",
  uploaded: "Uploaded",
  transcribing: "Transcribing",
  transcribed: "Transcribed",
  generating: "Generating notes",
  ready_for_review: "Ready for review",
  approved: "Approved",
  failed: "Failed",
};

function statusTone(status: Sermon["status"]): string {
  if (status === "approved") return "green";
  if (status === "ready_for_review") return "purple";
  if (status === "failed") return "grey";
  return "blue";
}

function formatDate(value: string | null): string {
  if (!value) return "Date not set";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "Date not set"
    : new Intl.DateTimeFormat("en", { day: "numeric", month: "short", year: "numeric" }).format(date);
}

export default function HomePage() {
  const router = useRouter();
  const [sermons, setSermons] = useState<Sermon[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const session = getSession();
    if (!session?.access_token) {
      router.replace("/login");
      return;
    }

    apiRequest<Sermon[]>("/sermons", { token: session.access_token })
      .then(setSermons)
      .catch((err: unknown) => {
        const message = err instanceof Error ? err.message : "Unable to load your sermons.";
        if (message.toLowerCase().includes("credentials") || message.toLowerCase().includes("token")) {
          clearSession();
          router.replace("/login");
          return;
        }
        setError(message);
      })
      .finally(() => setLoading(false));
  }, [router]);

  const stats = useMemo(() => [
    { label: "Total sermons", value: sermons.length, detail: "In this church workspace", icon: "▤", color: "purple" },
    { label: "Approved sermons", value: sermons.filter(s => s.status === "approved").length, detail: "Reviewed and approved", icon: "✓", color: "green" },
    { label: "Awaiting review", value: sermons.filter(s => s.status === "ready_for_review").length, detail: "Notes ready for review", icon: "≋", color: "blue" },
    { label: "In progress", value: sermons.filter(s => ["uploaded", "transcribing", "transcribed", "generating"].includes(s.status)).length, detail: "Processing or awaiting notes", icon: "◷", color: "orange" },
  ], [sermons]);

  function signOut() {
    clearSession();
    router.replace("/login");
  }

  return (
    <main className="dashboard">
      <aside className="sidebar">
        <Link href="/" className="brand"><span className="brandIcon">✝</span><span>TheJust <b>Note</b></span></Link>
        <div className="workspace-label">YOUR WORKSPACE</div>
        <div className="org-selector"><span className="church-icon">♜</span><span>Church workspace</span><span className="chevron">⌄</span></div>
        <div className="nav-label">MAIN MENU</div>
        <nav className="navigation">
          <Link href="/" className="nav-link active"><span>▦</span> Dashboard</Link>
          <Link href="/sermons" className="nav-link"><span>▤</span> Sermons</Link>
          <Link href="/sermons/new" className="nav-link"><span>＋</span> New sermon</Link>
        </nav>
        <div className="nav-label secondary-label">ACCOUNT</div>
        <nav className="navigation">
          <button type="button" className="nav-link signout-link" onClick={signOut}><span>↪</span> Sign out</button>
        </nav>
        <div className="sidebar-footer">
          <div className="avatar">TN</div>
          <div className="profile-info"><b>Your account</b><small>Workspace member</small></div>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="mobile-brand">✝ TheJust Note</div>
          <div className="breadcrumb">Church workspace</div>
          <div className="topbar-right"><button type="button" className="signout-button" onClick={signOut}>Sign out</button></div>
        </header>

        <div className="page-content">
          <section className="welcome-banner">
            <div className="welcome-copy">
              <span className="eyebrow">YOUR MINISTRY WORKSPACE</span>
              <h1>Welcome to TheJust Note. <span>👋</span></h1>
              <p>Your church sermons and notes, organised in one workspace.</p>
            </div>
            <div className="welcome-art" aria-hidden="true"><span>✝</span></div>
          </section>

          <section className="stats-grid">
            {stats.map(stat => (
              <article className="stat-card" key={stat.label}>
                <div className={`stat-icon ${stat.color}`}>{stat.icon}</div>
                <div><strong>{stat.value}</strong><span>{stat.label}</span><small>{stat.detail}</small></div>
              </article>
            ))}
          </section>

          <div className="dashboard-grid">
            <div className="primary-column">
              <section className="quick-actions">
                <Link href="/sermons/new" className="action-card"><span className="action-icon purple">＋</span><span className="action-copy"><b>Create sermon</b><small>Add a new sermon record</small></span><span className="action-arrow">›</span></Link>
                <Link href="/sermons/new" className="action-card"><span className="action-icon blue">↑</span><span className="action-copy"><b>Upload audio</b><small>Start with a recording</small></span><span className="action-arrow">›</span></Link>
                <Link href="/sermons" className="action-card"><span className="action-icon purple">▤</span><span className="action-copy"><b>Open library</b><small>Browse your sermons</small></span><span className="action-arrow">›</span></Link>
              </section>

              <section className="panel sermons-panel">
                <div className="panel-heading"><div><h2>Recent sermons</h2><p>Live records from your church workspace.</p></div><Link href="/sermons" className="view-link">View library <span>→</span></Link></div>
                {error && <p className="dashboard-message error-message">{error}</p>}
                {loading ? <p className="dashboard-message">Loading your sermons...</p> : sermons.length === 0 ? (
                  <div className="empty-sermons"><h3>No sermons yet</h3><p>Create your first sermon record to begin.</p><Link href="/sermons/new" className="primary">Create your first sermon</Link></div>
                ) : (
                  <div className="sermon-table">
                    <div className="sermon-row table-heading"><span>SERMON</span><span>PREACHER</span><span>DATE</span><span>STATUS</span></div>
                    {sermons.slice(0, 6).map(sermon => (
                      <div className="sermon-row" key={sermon.id}>
                        <div className="sermon-name"><b>{sermon.title}</b><small>{sermon.primary_scripture || "Scripture not added"}</small></div>
                        <span className="preacher">{sermon.preacher_name || "Not specified"}</span>
                        <span className="sermon-date">{formatDate(sermon.sermon_date || sermon.created_at)}</span>
                        <span className={`status-pill ${statusTone(sermon.status)}`}>{statusLabels[sermon.status]}</span>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </div>

            <aside className="right-column">
              <section className="panel workflow-panel">
                <div className="panel-heading"><div><h2><span className="sparkle">✧</span> Sermon workflow</h2><p>Current status across your workspace.</p></div></div>
                <div className="workflow-steps">
                  <div className="workflow-step"><span className="step-icon">1</span><div><b>Drafts</b><small>{sermons.filter(s => s.status === "draft").length} sermon records</small></div></div>
                  <div className="workflow-step"><span className="step-icon">2</span><div><b>Processing</b><small>{sermons.filter(s => ["uploaded", "transcribing", "generating"].includes(s.status)).length} in progress</small></div></div>
                  <div className="workflow-step"><span className="step-icon">3</span><div><b>Review</b><small>{sermons.filter(s => s.status === "ready_for_review").length} awaiting review</small></div></div>
                  <div className="workflow-step"><span className="step-icon">✓</span><div><b>Approved</b><small>{sermons.filter(s => s.status === "approved").length} approved sermons</small></div></div>
                </div>
                <Link href="/sermons" className="workflow-button">Open sermon library <span>→</span></Link>
              </section>
              <section className="help-card"><span className="help-icon">✧</span><h2>Your message matters.</h2><p>Keep every sermon organised, searchable and ready for your church.</p><Link href="/sermons/new">Create a sermon →</Link></section>
            </aside>
          </div>
          <footer className="dashboard-footer"><span>TheJust Note</span><span>Your Sermon. Your Notes. Your Ministry.</span></footer>
        </div>
      </section>
    </main>
  );
}
