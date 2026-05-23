// Thin client for the FastAPI middleware. Server components call these directly.
// TODO(frontend): wire to real endpoints once the API returns data.

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type CompanyDistribution = {
  company: string;
  rows: Array<{
    role_family: string;
    level: string;
    p50: number;
    p75: number;
    p90: number;
    sample_size: number;
  }>;
  citedUrl?: string;
};

export type Offer = {
  company: string;
  role_family: string;
  level: string;
  location: string;
  base: number;
  yoe: number;
};

async function getJSON<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store", ...init });
  if (!res.ok) throw new Error(`API ${path} -> ${res.status}`);
  return res.json() as Promise<T>;
}

export const getCompany = (slug: string) =>
  getJSON<CompanyDistribution>(`/company/${encodeURIComponent(slug)}`);

export const listPublished = () => getJSON<{ pages: Array<{ company: string; url: string }> }>("/index");

export const postNegotiate = (offer: Offer) =>
  getJSON<{ report: string }>("/negotiate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(offer),
  });
