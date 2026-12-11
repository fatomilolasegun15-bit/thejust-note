"use client";
import { useState } from "react";

export default function NewSermonPage() {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [preacher, setPreacher] = useState("");
  const [scripture, setScripture] = useState("");
  return <main className="newPage"><a href="/" className="back">← Back to dashboard</a><div className="newHeader"><span className="eyebrow">SERMON WORKSPACE</span><h1>Create a sermon</h1><p>Add sermon details, then upload an audio recording for transcription and AI note generation.</p></div>
    <form className="formCard" onSubmit={e => { e.preventDefault(); alert("Connect the API to save this sermon. The interface is ready for integration."); }}>
      <label>Sermon title<input required value={title} onChange={e=>setTitle(e.target.value)} placeholder="e.g. Walking in spiritual authority" /></label>
      <div className="twoCol"><label>Preacher name<input value={preacher} onChange={e=>setPreacher(e.target.value)} placeholder="Name of minister" /></label><label>Primary Bible text<input value={scripture} onChange={e=>setScripture(e.target.value)} placeholder="e.g. Matthew 16:19" /></label></div>
      <label>Audio recording</label><label className="upload"><input type="file" accept="audio/*,video/mp4" onChange={e=>setFile(e.target.files?.[0] ?? null)} /><span className="uploadIcon">↑</span><b>{file ? file.name : "Choose an audio file"}</b><small>{file ? `${(file.size / 1024 / 1024).toFixed(1)} MB selected` : "MP3, WAV, M4A, WEBM or MP4. Maximum 500 MB."}</small></label>
      <div className="formFooter"><span>AI-generated notes will be saved as a draft for review.</span><button className="primary" type="submit">Continue to transcription →</button></div>
    </form>
  </main>;
}
