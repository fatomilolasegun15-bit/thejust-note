"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { apiRequest } from "@/lib/api";
import { getSession } from "@/lib/auth";

type CreatedSermon = {
  id: string;
  title: string;
  status: string;
};

export default function NewSermonPage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [preacher, setPreacher] = useState("");
  const [scripture, setScripture] = useState("");
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [created, setCreated] = useState<CreatedSermon | null>(null);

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
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save this sermon. Please try again.");
    } finally {
      setBusy(false);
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
          <p className="mutedText">Audio upload and transcription are not connected yet. Your sermon record is safely created.</p>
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
        <p>Add the sermon details below. You can attach an audio recording after the upload service is connected.</p>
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

        <div className="uploadNotice">
          <span className="uploadIcon">↑</span>
          <div><b>Audio upload is the next integration step</b><small>Your sermon details will be saved now. Audio files are not uploaded from this form yet.</small></div>
        </div>

        {error && <p className="authError" role="alert">{error}</p>}

        <div className="formFooter">
          <span>Your sermon record will be saved in the active church workspace.</span>
          <button className="primary" type="submit" disabled={busy}>{busy ? "Saving sermon..." : "Save sermon →"}</button>
        </div>
      </form>
    </main>
  );
}
