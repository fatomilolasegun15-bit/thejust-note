import Link from "next/link";

const stats = [
  ["Sermons this month", "18", "+4 this week"],
  ["Minutes transcribed", "642", "Across your church"],
  ["Notes awaiting review", "3", "Ready for your team"],
  ["Team members", "12", "Across 2 departments"],
];

export default function HomePage() {
  return <main className="shell">
    <aside className="sidebar">
      <div className="brand"><span className="brandIcon">TJ</span><span>SermonNote <b>AI</b></span></div>
      <div className="org">LIVING WORD MINISTRY <span>⌄</span></div>
      <nav><a className="active" href="/">▦　 Overview</a><a href="/sermons">▤　 Sermon library</a><a href="/sermons/new">＋　 New sermon</a><a href="/team">♙　 Team members</a><a href="/settings">⚙　 Settings</a></nav>
      <div className="sidebarBottom"><div className="avatar">PA</div><div><b>Pastor Admin</b><small>Church administrator</small></div><span>•••</span></div>
    </aside>
    <section className="content">
      <header><div><small className="eyebrow">THURSDAY, DECEMBER 11, 2026</small><h1>Good evening, Pastor.</h1><p>Here is what is happening with your sermon library.</p></div><Link className="primary" href="/sermons/new">＋ Create sermon</Link></header>
      <section className="stats">{stats.map(([label,value,detail]) => <article className="stat" key={label}><span>{label}</span><strong>{value}</strong><small>{detail}</small></article>)}</section>
      <section className="panel"><div className="panelHead"><div><h2>Recent sermons</h2><p>Your church's latest sermon records.</p></div><Link href="/sermons">View library →</Link></div>
        <div className="table"><div className="tableRow tableHeader"><span>SERMON</span><span>PREACHER</span><span>DATE</span><span>STATUS</span></div>
          <div className="tableRow"><span><b>Walking in spiritual authority</b><small>Matthew 16:19</small></span><span>Pastor Daniel</span><span>Dec 10, 2026</span><span className="pill green">Approved</span></div>
          <div className="tableRow"><span><b>The power of a renewed mind</b><small>Romans 12:2</small></span><span>Pastor Grace</span><span>Dec 8, 2026</span><span className="pill amber">Review needed</span></div>
          <div className="tableRow"><span><b>Faith that produces results</b><small>James 2:17</small></span><span>Pastor Daniel</span><span>Dec 6, 2026</span><span className="pill blue">Transcribed</span></div>
        </div>
      </section>
      <section className="bottomGrid"><article className="panel"><h2>Quick actions</h2><div className="quick"><Link href="/sermons/new"><span>🎙</span><b>Record a sermon</b><small>Capture a live message</small></Link><Link href="/sermons/new"><span>↑</span><b>Upload audio</b><small>Transcribe an existing recording</small></Link><Link href="/sermons"><span>✎</span><b>Review notes</b><small>Continue editing drafts</small></Link></div></article><article className="tip"><span>✦ AI WORKSPACE</span><h2>Keep every message organised.</h2><p>Turn sermon recordings into structured notes your church can review, share and revisit.</p><Link href="/sermons/new">Create your first sermon →</Link></article></section>
    </section>
  </main>;
}
