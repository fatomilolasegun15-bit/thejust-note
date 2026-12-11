"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import { getSession } from "@/lib/auth";

type CreatedSermon = { id: string; title: string; status: string };
type TranscriptResult = { id: string; version: number; language: string | null; full_text: string; segments: { start_seconds: number; end_seconds: number; text: string }[] };
type TranscriptionStatus = { status: string; transcript: TranscriptResult | null };

export default function NewSermonPage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [preacher, setPreacher] = useState("");
  const [scripture, setScripture] = useState("");
  const [description, setDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [created, setCreated] = useState<CreatedSermon | null>(null);
  const [audioUploaded, setAudioUploaded] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [transcript, setTranscript] = useState<TranscriptResult | null>(null);
  const [transcriptionError, setTranscriptionError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    const session = getSession();
    if (!session?.access_token) {
      router.replace("/login");
      return;
    }

    setBusy(true);
    try {
      const sermon = await apiRequest<CreatedSermon>("/sermons", {
        method: "POST",
        token: session.access_token,
        body: JSON.stringify({
          title: title.trim(),
          preacher_name: preacher.trim() || null,
          primary_scripture: scripture.trim() || null,
          description: description.trim() || null,
        }),
      });
      setCreated(sermon);

      if (file) {
        const formData = new FormData();
        formData.append("file", file);
        await apiRequest(`/sermons/${sermon.id}/audio`, {
          method: "POST",
          token: session.access_token,
          body: formData,
        });
        setAudioUploaded(true);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to complete the request. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  async function startTranscription() {
    if (!created) return;
    const session = getSession();
    if (!session?.access_token) {
      router.replace("/login");
      return;
    }
    setTranscribing(true);
    setTranscriptionError("");
    try {
      await apiRequest<{ task_id: string; status: string }>(`/sermons/${created.id}/transcribe`, {
        method: "POST",
        token: session.access_token,
      });
      for (let attempt = 0; attempt < 360; attempt += 1) {
        await new Promise(resolve => window.setTimeout(resolve, 3000));
        const result = await apiRequest<TranscriptionStatus>(`/sermons/${created.id}/transcription-status`, {
          token: session.access_token,
        });
        if (result.status === "transcribed" && result.transcript) {
          setTranscript(result.transcript);
          return;
        }
        if (result.status === "failed") {
          throw new Error("Transcription failed. Check your API configuration and try again.");
        }
      }
      throw new Error("Transcription is taking longer than expected. Return to the dashboard and check the sermon status.");
    } catch (err) {
      setTranscriptionError(err instanceof Error ? err.message : "Transcription failed. Please try again.");
    } finally {
      setTranscribing(false);
    }
  }

  if (created) {
    return (
      <main className="newPage">
        <div className="formCard successCard">
          <span className="successMark">✓</span>
          <span className="eyebrow">SERMON SAVED</span>
          <h1>Your sermon record is ready.</h1>
          <p><b>{created.title}</b> has been saved to your church workspace.</p>
          {file && audioUploaded && <p className="successText">Audio file uploaded successfully.</p>}
          {audioUploaded && !transcript && <div className="transcriptionAction"><p>Audio is ready. Start transcription to create a timestamped transcript.</p><button className="primary" type="button" onClick={startTranscription} disabled={transcribing}>{transcribing ? "Transcribing audio..." : "Start transcription →"}</button></div>}
          {transcriptionError && <p className="authError" role="alert">{transcriptionError}</p>}
          {transcript && <section className="transcriptPreview"><h2>Transcript ready</h2><p>Version {transcript.version}{transcript.language ? ` · ${transcript.language}` : ""}</p><pre>{transcript.full_text}</pre></section>}
          {file && !audioUploaded && <p className="authError" role="alert">The sermon record was saved, but audio upload failed: {error}</p>}
          {!file && <p className="mutedText">No audio file was selected. You can upload one later.</p>}
          <div className="formFooter">
            <Link href="/" className="back">Return to dashboard</Link>
            <button className="primary" type="button" onClick={() => router.push("/")}>View dashboard →</button>
          </div>
        </div>
      </main>
    );
  }

  return (
    <main className="newPage">
      <Link href="/" className="back">← Back to dashboard</Link>
      <div className="newHeader">
        <span className="eyebrow">SERMON WORKSPACE</span>
        <h1>Create a sermon</h1>
        <p>Add sermon details and optionally attach an audio recording.</p>
      </div>

      <form className="formCard" onSubmit={handleSubmit}>
        <label>
          Sermon title
          <input required minLength={2} maxLength={200} value={title} onChange={event => setTitle(event.target.value)} placeholder="e.g. Walking in spiritual authority" />
        </label>

        <div className="twoCol">
          <label>
            Preacher name
            <input maxLength={160} value={preacher} onChange={event => setPreacher(event.target.value)} placeholder="Name of minister" />
          </label>
          <label>
            Primary Bible text
            <input maxLength={200} value={scripture} onChange={event => setScripture(event.target.value)} placeholder="e.g. Matthew 16:19" />
          </label>
        </div>

        <label>
          Description or sermon summary
          <textarea rows={4} value={description} onChange={event => setDescription(event.target.value)} placeholder="Add a short description (optional)" />
        </label>

        <label>Audio recording</label>
        <label className="upload">
          <input type="file" accept=".mp3,.wav,.m4a,.mp4,.webm,audio/mpeg,audio/wav,audio/mp4,audio/webm,video/mp4" onChange={event => setFile(event.target.files?.[0] ?? null)} />
          <span className="uploadIcon">↑</span>
          <b>{file ? file.name : "Choose an audio file"}</b>
          <small>{file ? `${(file.size / 1024 / 1024).toFixed(1)} MB selected` : "MP3, WAV, M4A, WEBM or MP4. Maximum 500 MB."}</small>
        </label>

        {error && <p className="authError" role="alert">{error}</p>}

        <div className="formFooter">
          <span>Files upload to your church workspace.</span>
          <button className="primary" type="submit" disabled={busy}>{busy ? "Saving and uploading..." : "Save sermon →"}</button>
        </div>
      </form>
    </main>
  );
}
