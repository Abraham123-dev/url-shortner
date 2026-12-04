"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import styles from "./page.module.css";

type CreateUrlResponse = {
  short_url: string;
};

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export default function Home() {
  const [originalUrl, setOriginalUrl] = useState("");
  const [shortUrl, setShortUrl] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [copied, setCopied] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsLoading(true);
    setErrorMessage("");
    setShortUrl("");
    setCopied(false);

    try {
      const response = await fetch(
        `${API_BASE_URL.replace(/\/+$/, "")}/urls`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ original_url: originalUrl.trim() }),
        },
      );

      if (response.status === 422) {
        throw new Error("Enter a valid HTTP or HTTPS URL.");
      }

      if (!response.ok) {
        throw new Error("Could not shorten this URL. Please try again.");
      }

      const data = (await response.json()) as CreateUrlResponse;
      setShortUrl(data.short_url);
    } catch (error) {
      setErrorMessage(
        error instanceof TypeError
          ? "Could not reach the API. Make sure the backend is running."
          : error instanceof Error
            ? error.message
            : "Something went wrong. Please try again.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  async function copyShortUrl() {
    try {
      await navigator.clipboard.writeText(shortUrl);
      setCopied(true);
      setErrorMessage("");
    } catch {
      setErrorMessage("Could not copy automatically. Select the link to copy it.");
    }
  }

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <Link className={styles.brand} href="/" aria-label="URL Shortener home">
          <span className={styles.brandMark} aria-hidden="true">
            s
          </span>
          <span>shortlink</span>
        </Link>
        <span className={styles.headerNote}>A simpler way to share</span>
      </header>

      <main className={styles.main}>
        <section className={styles.content} aria-labelledby="page-title">
          <p className={styles.eyebrow}>URL SHORTENER</p>
          <h1 className={styles.title} id="page-title">
            Make long links
            <br />
            <span>short and simple.</span>
          </h1>
          <p className={styles.description}>
            Paste a link below to create one that is easier to share.
          </p>

          <form className={styles.form} onSubmit={handleSubmit}>
            <label className={styles.label} htmlFor="original-url">
              Your long URL
            </label>
            <div className={styles.formRow}>
              <input
                className={styles.input}
                id="original-url"
                name="originalUrl"
                type="url"
                placeholder="https://example.com/your-long-link"
                value={originalUrl}
                onChange={(event) => setOriginalUrl(event.target.value)}
                required
              />
              <button
                className={styles.submitButton}
                type="submit"
                disabled={isLoading}
                aria-busy={isLoading}
              >
                {isLoading ? (
                  <span className={styles.loadingState} aria-live="polite">
                    <span className={styles.spinner} aria-hidden="true" />
                    <span>Creating...</span>
                  </span>
                ) : (
                  "Shorten link"
                )}
              </button>
            </div>
          </form>

          {errorMessage && (
            <p className={styles.error} role="alert">
              {errorMessage}
            </p>
          )}

          {shortUrl && (
            <div className={styles.result} aria-live="polite">
              <div className={styles.resultText}>
                <span className={styles.resultLabel}>Your short link</span>
                <a className={styles.shortUrl} href={shortUrl}>
                  {shortUrl}
                </a>
              </div>
              <button
                className={styles.copyButton}
                type="button"
                onClick={copyShortUrl}
              >
                {copied ? "Copied" : "Copy"}
              </button>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
