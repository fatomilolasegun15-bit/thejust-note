
import Link from "next/link";

const stats = [
  { label: "Total sermons", value: "42", detail: "Across your church", icon: "▤", color: "purple" },
  { label: "Approved notes", value: "36", detail: "Ready to share", icon: "✓", color: "green" },
  { label: "Transcripts", value: "42", detail: "Audio converted to text", icon: "≋", color: "blue" },
  { label: "Team members", value: "12", detail: "Across your workspace", icon: "♙", color: "orange" },
];

const sermons = [
  { title: "Walking in Spiritual Authority", scripture: "Matthew 16:19", preacher: "Pastor Daniel", date: "Dec 10, 2026", status: "Approved", tone: "green" },
  { title: "The Power of a Renewed Mind", scripture: "Romans 12:2", preacher: "Pastor Grace", date: "Dec 8, 2026", status: "Ready for review", tone: "purple" },
  { title: "Faith That Produces Results", scripture: "James 2:17", preacher: "Pastor Daniel", date: "Dec 6, 2026", status: "Transcribed", tone: "blue" },
  { title: "A Heart of Worship", scripture: "Psalm 95:1–7", preacher: "Pastor Grace", date: "Dec 4, 2026", status: "Generating notes", tone: "blue" },
  { title: "Growing in Christ", scripture: "2 Peter 3:18", preacher: "Pastor Daniel", date: "Dec 2, 2026", status: "Uploaded", tone: "grey" },
];

const activities = [
  { icon: "▤", title: "Sermon notes approved", detail: "Walking in Spiritual Authority", time: "2 hours ago" },
  { icon: "↑", title: "Transcript generated", detail: "The Power of a Renewed Mind", time: "4 hours ago" },
  { icon: "♙", title: "New team member added", detail: "Sarah M. · Editor", time: "Yesterday" },
  { icon: "≋", title: "Audio uploaded", detail: "A Heart of Worship", time: "Yesterday" },
];

export default function HomePage() {
  return (
    <main className="dashboard">
      <aside className="sidebar">
        <Link href="/" className="brand">
          <span className="brandIcon">✝</span>
          <span>TheJust <b>Note</b></span>
        </Link>

        <div className="workspace-label">YOUR WORKSPACE</div>
        <button className="org-selector">
          <span className="church-icon">♜</span>
          <span>Living Word Ministry</span>
          <span className="chevron">⌄</span>
        </button>

        <div className="nav-label">MAIN MENU</div>
        <nav className="navigation">
          <Link href="/" className="nav-link active"><span>▦</span> Dashboard</Link>
          <Link href="/sermons" className="nav-link"><span>▤</span> Sermons</Link>
          <Link href="/sermons/new" className="nav-link"><span>＋</span> New sermon</Link>
          <Link href="/sermons/new" className="nav-link"><span>♩</span> Record audio</Link>
          <Link href="/sermons" className="nav-link"><span>≋</span> Transcripts</Link>
          <Link href="/sermons" className="nav-link"><span>▧</span> Sermon notes</Link>
        </nav>

        <div className="nav-label secondary-label">MANAGEMENT</div>
        <nav className="navigation">
          <Link href="/team" className="nav-link"><span>♙</span> Team and roles</Link>
          <Link href="/settings" className="nav-link"><span>⚙</span> Church settings</Link>
        </nav>

        <div className="storage-card">
          <div className="storage-heading">Storage usage</div>
          <div className="storage-track"><span /></div>
          <div className="storage-caption">18.4 GB of 50 GB used</div>
        </div>

        <div className="sidebar-footer">
          <div className="avatar">PA</div>
          <div className="profile-info">
            <b>Pastor Admin</b>
            <small>Church administrator</small>
          </div>
          <span className="more">•••</span>
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="mobile-brand">✝ TheJust Note</div>
          <div className="breadcrumb">Living Word Ministry <span>⌄</span></div>
          <div className="topbar-right">
            <label className="search-box">
              <span>⌕</span>
              <input type="search" placeholder="Search sermons, notes or transcripts..." />
            </label>
            <button className="notification" aria-label="Notifications">♧<i /></button>
            <div className="top-profile">
              <div className="avatar">PA</div>
              <b>Pastor Admin</b>
              <span>⌄</span>
            </div>
          </div>
        </header>

        <div className="page-content">
          <section className="welcome-banner">
            <div className="welcome-copy">
              <span className="eyebrow">YOUR MINISTRY WORKSPACE</span>
              <h1>Welcome back, Pastor. <span>👋</span></h1>
              <p>Turn your sermons into clear, biblical and shareable notes with AI.</p>
            </div>
            <div className="welcome-art" aria-hidden="true">
              <span>✝</span>
            </div>
          </section>

          <section className="stats-grid">
            {stats.map((stat) => (
              <article className="stat-card" key={stat.label}>
                <div className={`stat-icon ${stat.color}`}>{stat.icon}</div>
                <div>
                  <strong>{stat.value}</strong>
                  <span>{stat.label}</span>
                  <small>{stat.detail}</small>
                </div>
              </article>
            ))}
          </section>

          <div className="dashboard-grid">
            <div className="primary-column">
              <section className="quick-actions">
                <Link href="/sermons/new" className="action-card">
                  <span className="action-icon purple">♩</span>
                  <span className="action-copy">
                    <b>Record sermon</b>
                    <small>Record a new message</small>
                  </span>
                  <span className="action-arrow">›</span>
                </Link>

                <Link href="/sermons/new" className="action-card">
                  <span className="action-icon blue">↑</span>
                  <span className="action-copy">
                    <b>Upload audio</b>
                    <small>Upload an existing recording</small>
                  </span>
                  <span className="action-arrow">›</span>
                </Link>

                <Link href="/sermons/new" className="action-card">
                  <span className="action-icon purple">＋</span>
                  <span className="action-copy">
                    <b>New sermon</b>
                    <small>Create a sermon record</small>
                  </span>
                  <span className="action-arrow">›</span>
                </Link>
              </section>

              <section className="panel sermons-panel">
                <div className="panel-heading">
                  <div>
                    <h2>Recent sermons</h2>
                    <p>Your church&apos;s latest sermon records.</p>
                  </div>
                  <Link href="/sermons" className="view-link">View library <span>→</span></Link>
                </div>

                <div className="sermon-table">
                  <div className="sermon-row table-heading">
                    <span>SERMON</span>
                    <span>PREACHER</span>
                    <span>DATE</span>
                    <span>STATUS</span>
                  </div>

                  {sermons.map((sermon) => (
                    <div className="sermon-row" key={sermon.title}>
                      <div className="sermon-name">
                        <b>{sermon.title}</b>
                        <small>{sermon.scripture}</small>
                      </div>
                      <span className="preacher">{sermon.preacher}</span>
                      <span className="sermon-date">{sermon.date}</span>
                      <span className={`status-pill ${sermon.tone}`}>{sermon.status}</span>
                    </div>
                  ))}
                </div>
              </section>

              <section className="panel activity-panel">
                <div className="panel-heading">
                  <div>
                    <h2>Quick access</h2>
                    <p>Continue working on your ministry content.</p>
                  </div>
                </div>
                <div className="quick-links">
                  <Link href="/sermons"><span>▤</span><b>Sermon library</b><small>Browse all sermons</small></Link>
                  <Link href="/sermons"><span>▧</span><b>Review notes</b><small>Check pending drafts</small></Link>
                  <Link href="/team"><span>♙</span><b>Manage team</b><small>View your members</small></Link>
                </div>
              </section>
            </div>

            <aside className="right-column">
              <section className="panel workflow-panel">
                <div className="panel-heading">
                  <div>
                    <h2><span className="sparkle">✧</span> AI workflow</h2>
                    <p>Your sermon processing journey.</p>
                  </div>
                </div>

                <div className="workflow-steps">
                  <div className="workflow-step complete">
                    <span className="step-icon">✓</span>
                    <div><b>Audio uploaded</b><small>Recording received</small></div>
                  </div>
                  <div className="workflow-step complete">
                    <span className="step-icon">✓</span>
                    <div><b>Transcript generated</b><small>Speech converted to text</small></div>
                  </div>
                  <div className="workflow-step complete">
                    <span className="step-icon">✓</span>
                    <div><b>Notes generated</b><small>Structured sermon notes</small></div>
                  </div>
                  <div className="workflow-step pending">
                    <span className="step-icon">4</span>
                    <div><b>Review and approve</b><small>Edit and approve for sharing</small></div>
                  </div>
                </div>

                <Link href="/sermons" className="workflow-button">Continue review <span>→</span></Link>
              </section>

              <section className="panel recent-activity">
                <div className="panel-heading">
                  <div>
                    <h2>Recent activity</h2>
                    <p>Latest workspace updates.</p>
                  </div>
                </div>
                <div className="activity-list">
                  {activities.map((activity) => (
                    <div className="activity-item" key={activity.title}>
                      <span className="activity-icon">{activity.icon}</span>
                      <div className="activity-copy">
                        <b>{activity.title}</b>
                        <small>{activity.detail}</small>
                      </div>
                      <span className="activity-time">{activity.time}</span>
                    </div>
                  ))}
                </div>
              </section>

              <section className="help-card">
                <span className="help-icon">✧</span>
                <h2>Your message matters.</h2>
                <p>Keep every sermon organised, searchable and ready to share with your church.</p>
                <Link href="/sermons/new">Create a sermon →</Link>
              </section>
            </aside>
          </div>

          <footer className="dashboard-footer">
            <span>TheJust Note</span>
            <span>Your Sermon. Your Notes. Your Ministry.</span>
          </footer>
        </div>
      </section>
    </main>
  );
}
