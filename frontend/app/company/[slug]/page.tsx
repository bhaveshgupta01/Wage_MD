// Server component — fetches the percentile distribution from the FastAPI middleware.
import { getCompany } from "@/lib/api";

export const dynamic = "force-dynamic"; // rendered per-request (depends on the live API)

const fmt = (n: number) => "$" + n.toLocaleString();

export default async function CompanyPage({ params }: { params: { slug: string } }) {
  let data;
  try {
    data = await getCompany(params.slug);
  } catch {
    return (
      <div className="flex flex-col gap-3">
        <h1 className="text-2xl font-semibold tracking-tight">
          {params.slug.replace(/-/g, " ")}
        </h1>
        <p className="text-neutral-500">Could not reach the API. Is it running on :8000?</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">{data.company}</h1>
        <p className="text-neutral-600">
          {data.total_filings.toLocaleString()} DOL-verified filings (PERM + H-1B LCA). Wages
          annualized; percentiles computed in ClickHouse.
        </p>
      </div>

      {data.rows.length === 0 ? (
        <p className="text-neutral-500">No leveled rows yet for this company.</p>
      ) : (
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-neutral-300 text-left text-neutral-500">
              <th className="py-2">Role</th>
              <th className="py-2">Level</th>
              <th className="py-2">p50</th>
              <th className="py-2">p75</th>
              <th className="py-2">p90</th>
              <th className="py-2">n</th>
            </tr>
          </thead>
          <tbody>
            {data.rows.map((r, i) => (
              <tr key={i} className="border-b border-neutral-100">
                <td className="py-2 font-medium">{r.role_family}</td>
                <td className="py-2">{r.level}</td>
                <td className="py-2">{fmt(r.p50)}</td>
                <td className="py-2">{fmt(r.p75)}</td>
                <td className="py-2">{fmt(r.p90)}</td>
                <td className="py-2 text-neutral-500">{r.sample_size}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {data.citedUrl ? (
        <a href={data.citedUrl} target="_blank" rel="noreferrer" className="text-sm text-blue-700 underline">
          Read the public, cited brief on cited.md →
        </a>
      ) : (
        <p className="text-sm text-neutral-400">No published brief yet.</p>
      )}
    </div>
  );
}
