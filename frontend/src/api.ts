// All backend assumptions live in this file. Adjust paths / field names here.
const BASE_URL: string = "http://localhost:8000/api/pdf";

export interface Source {
  page_number: number;
  text: string;
}

export interface UploadResponse {
  document_id: string;
  filename: string;
}

export interface AskResponse {
  answer: string;
  sources?: Source[];
}

export interface DeleteResponse {
  message: string;
  document_id: string;
}

async function handle<T>(res: Response, fallbackMessage: string): Promise<T> {
  if (!res.ok) {
    let message = fallbackMessage;
    try {
      const body: { detail?: unknown } = await res.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // response had no JSON body; keep the fallback
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export async function uploadPdf(file: File): Promise<UploadResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/upload-pdf`, { method: "POST", body: form });
  return handle<UploadResponse>(res, "Upload failed.");
}

export async function askQuestion(question: string, documentId: string): Promise<AskResponse> {
  const res = await fetch(`${BASE_URL}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, document_id: documentId }),
  });
  return handle<AskResponse>(res, "Could not get an answer.");
}

export async function deleteDocument(documentId: string): Promise<DeleteResponse> {
  const res = await fetch(`${BASE_URL}/${documentId}`, { method: "DELETE" });
  return handle<DeleteResponse>(res, "Could not delete the document.");
}