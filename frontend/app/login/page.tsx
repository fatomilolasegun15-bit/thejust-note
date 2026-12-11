"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { apiRequest } from "@/lib/api";
import { saveSession, type AuthSession } from "@/lib/auth";

type RegisterResponse = {
  organisation: { id: string; name: string; slug: string };
};

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [organisationId, setOrganisationId] = useState("");
  const [fullName, setFullName] = useState("");
  const [organisationName, setOrganisationName] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");

    try {
      let workspaceId = organisationId.trim();

      if (mode === "register") {
        const created = await apiRequest<RegisterResponse>("/auth/register", {
          method: "POST",
          body: JSON.stringify({
            full_name: fullName.trim(),
            organisation_name: organisationName.trim(),
            email: email.trim(),
            password,
          }),
        });
        workspaceId = created.organisation.id;
      }

      const session = await apiRequest<AuthSession>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: email.trim(),
          password,
          organisation_id: workspaceId,
        }),
      });

      saveSession(session);
      router.replace("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to sign in. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="authPage">
      <section className="authCard">
        <Link href="/" className="authBrand"><span>✝</span> TheJust Note</Link>
        <span className="eyebrow">YOUR MINISTRY WORKSPACE</span>
        <h1>{mode === "login" ? "Welcome back" : "Create your church workspace"}</h1>
        <p className="authIntro">
          {mode === "login"
            ? "Sign in to continue to your sermon library."
            : "Set up your church account to start organising sermons."}
        </p>

        <form onSubmit={handleSubmit} className="authForm">
          {mode === "register" && (
            <>
              <label>Your full name
                <input required minLength={2} maxLength={180} value={fullName} onChange={e => setFullName(e.target.value)} placeholder="Full name" />
              </label>
              <label>Church or organisation name
                <input required minLength={2} maxLength={180} value={organisationName} onChange={e => setOrganisationName(e.target.value)} placeholder="Church name" />
              </label>
            </>
          )}
          <label>Email address
            <input required type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" />
          </label>
          <label>Password
            <input required type="password" minLength={12} maxLength={128} autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 12 characters" />
          </label>
          {mode === "login" && (
            <label>Church workspace ID
              <input required value={organisationId} onChange={e => setOrganisationId(e.target.value)} placeholder="Your organisation UUID" />
              <small>Enter the workspace ID provided when your church account was created.</small>
            </label>
          )}

          {error && <p className="authError" role="alert">{error}</p>}
          <button className="primary authSubmit" type="submit" disabled={busy}>
            {busy ? "Please wait..." : mode === "login" ? "Sign in" : "Create workspace"}
          </button>
        </form>

        <p className="authSwitch">
          {mode === "login" ? "New to TheJust Note?" : "Already have a workspace?"}{" "}
          <button type="button" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
            {mode === "login" ? "Create an account" : "Sign in"}
          </button>
        </p>
      </section>
    </main>
  );
}
