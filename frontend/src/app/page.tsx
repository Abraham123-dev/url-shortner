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
        <a className={styles.headerCta} href="#shorten">
          Make a link <span aria-hidden="true">→</span>
        </a>
      </header>

      <main className={styles.main}>
        <section className={styles.content} aria-label="Create a short link">
          <div className={styles.intro} aria-labelledby="page-title">
            <p className={styles.eyebrow}>URL SHORTENER</p>
            <h1 className={styles.title} id="page-title">
              <span className={styles.titleMuted}>Long links</span>
              <br />
              meet <span className={styles.titleAccent}>short.</span>
            </h1>
            <p className={styles.description}>
              One clean link, ready to share.
            </p>

            <div
              className={styles.flowDiagram}
              role="img"
              aria-label="A long URL becomes a short link"
            >
              <div className={styles.flowStep}>
                <span className={styles.flowIcon} aria-hidden="true">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path
                      d="M10 13.5a4 4 0 0 0 5.66 0l3-3A4 4 0 0 0 13 4.84l-1.72 1.72"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1.7"
                    />
                    <path
                      d="M14 10.5a4 4 0 0 0-5.66 0l-3 3A4 4 0 0 0 11 19.16l1.72-1.72"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1.7"
                    />
                  </svg>
                </span>
                <span className={styles.flowText}>
                  <span className={styles.flowLabel}>LONG URL</span>
                  <span className={styles.flowExample}>many characters</span>
                </span>
              </div>

              <svg
                className={styles.flowArrow}
                viewBox="0 0 64 24"
                fill="none"
                aria-hidden="true"
              >
                <path
                  d="M2 12h56m-8-8 8 8-8 8"
                  stroke="currentColor"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="1.5"
                />
              </svg>

              <div className={styles.flowStep}>
                <span className={styles.flowIcon} aria-hidden="true">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path
                      d="M9.5 14.5 14.5 9.5m-7.7 7.7 2.1-2.1m6.2-6.2 2.1-2.1a3 3 0 0 1 4.2 4.2l-2.1 2.1m-9.4 4.2-2.1 2.1a3 3 0 0 1-4.2-4.2l2.1-2.1"
                      stroke="currentColor"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="1.7"
                    />
                  </svg>
                </span>
                <span className={styles.flowText}>
                  <span className={styles.flowLabel}>SHORT LINK</span>
                  <span className={styles.flowExample}>ready to share</span>
                </span>
              </div>
            </div>
          </div>

          <div className={styles.formPanel}>
            <form className={styles.form} id="shorten" onSubmit={handleSubmit}>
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
                  className={`${styles.copyButton} ${
                    copied ? styles.copyButtonCopied : ""
                  }`}
                  type="button"
                  onClick={copyShortUrl}
                  aria-live="polite"
                >
                  {copied ? (
                    <span className={styles.copyFeedback}>
                      <svg
                        className={styles.copyCheck}
                        viewBox="0 0 20 20"
                        fill="none"
                        aria-hidden="true"
                      >
                        <path
                          d="m4 10.5 4 4 8-9"
                          stroke="currentColor"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth="2"
                        />
                      </svg>
                      <span>Copied</span>
                    </span>
                  ) : (
                    "Copy"
                  )}
                </button>
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
