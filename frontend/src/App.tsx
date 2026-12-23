import { useEffect, useRef, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { askQuestion, deleteDocument, uploadPdf } from "./api";
import type { Source } from "./api";
import "./App.css";

interface Doc {
  document_id: string;
  filename: string;
}

interface Message {
  role: "user" | "assistant";
  text: string;
  sources?: Source[];
  isError?: boolean;
}

function errorMessage(err: unknown): string {
  return err instanceof Error ? err.message : "Something went wrong.";
}

export default function App() {
  const [doc, setDoc] = useState<Doc | null>(null);
  const [uploading, setUploading] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, asking]);

  async function handleFile(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = ""; // allow re-selecting the same file later
    if (!file) return;
    if (file.type !== "application/pdf") {
      setError("Please choose a PDF file.");
      return;
    }
    setError("");
    setUploading(true);
    try {
      const data = await uploadPdf(file);
      setDoc({ document_id: data.document_id, filename: data.filename ?? file.name });
      setMessages([]);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete() {
    if (!doc) return;
    setError("");
    try {
      await deleteDocument(doc.document_id);
      setDoc(null);
      setMessages([]);
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  async function handleAsk(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const q = question.trim();
    if (!q || !doc || asking) return;
    setQuestion("");
    setMessages((m) => [...m, { role: "user", text: q }]);
    setAsking(true);
    try {
      const data = await askQuestion(q, doc.document_id);
      setMessages((m) => [
        ...m,
        { role: "assistant", text: data.answer, sources: data.sources ?? [] },
      ]);
    } catch (err) {
      setMessages((m) => [...m, { role: "assistant", text: errorMessage(err), isError: true }]);
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Chat with your PDF</h1>
        {doc && (
          <div className="doc-bar">
            <span className="doc-name" title={doc.filename}>
              {doc.filename}
            </span>
            <button className="danger" onClick={handleDelete}>
              Delete
            </button>
          </div>
        )}
      </header>

      {error && <div className="banner">{error}</div>}

      {!doc ? (
        <label className={`dropzone ${uploading ? "busy" : ""}`}>
          <input type="file" accept="application/pdf" onChange={handleFile} disabled={uploading} />
          {uploading ? "Uploading and indexing…" : "Click to upload a PDF"}
        </label>
      ) : (
        <main className="chat">
          <div className="messages">
            {messages.length === 0 && (
              <p className="hint">Ask a question about “{doc.filename}”.</p>
            )}
            {messages.map((m, i) => (
              <div key={i} className={`msg ${m.role} ${m.isError ? "error" : ""}`}>
                <p>{m.text}</p>
                {m.sources && m.sources.length > 0 && (
                  <details>
                    <summary>
                      Sources (pages {[...new Set(m.sources.map((s) => s.page_number))].join(", ")})
                    </summary>
                    {m.sources.map((s, j) => (
                      <blockquote key={j}>
                        <strong>Page {s.page_number}</strong>
                        <br />
                        {s.text}
                      </blockquote>
                    ))}
                  </details>
                )}
              </div>
            ))}
            {asking && <div className="msg assistant typing">Thinking…</div>}
            <div ref={bottomRef} />
          </div>

          <form className="composer" onSubmit={handleAsk}>
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Ask something about the PDF…"
              disabled={asking}
            />
            <button type="submit" disabled={asking || !question.trim()}>
              Send
            </button>
          </form>
        </main>
      )}
    </div>
  );
}