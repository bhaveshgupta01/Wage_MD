// Lists all published cited.md pages (server component).
import { listPublished } from "@/lib/api";

export const dynamic = "force-dynamic"; // rendered per-request (depends on the live API)

export default async function IndexPage() {
  let pages: Awaited<ReturnType<typeof listPublished>>["pages"] = [];
  try {
    pages = (await listPublished()).pages;
  } catch {
    return (
      <div className="flex flex-col gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">Published index</h1>
        <p className="text-neutral-500">Could not reach the API.</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold tracking-tight">Published index</h1>
      <p className="text-neutral-600">
        Public, agent-discoverable salary briefs — published to cited.md, every number cited to a
        DOL case number.
      </p>
      {pages.length === 0 ? (
        <p className="text-sm text-neutral-400">No briefs published yet.</p>
      ) : (
        <ul className="flex flex-col gap-2 text-sm">
          {pages.map((p, i) => (
            <li key={i} className="flex items-center justify-between border-b border-neutral-100 py-2">
              <a href={p.url} target="_blank" rel="noreferrer" className="font-medium text-blue-700 underline">
                {p.company}
              </a>
              <span className="text-neutral-400">
                {p.sample_size} filings · {p.last_published?.slice(0, 10)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
