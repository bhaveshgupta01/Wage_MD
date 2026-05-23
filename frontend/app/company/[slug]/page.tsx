// Server component — will query ClickHouse (via FastAPI) for percentile distributions.
// Skeleton renders the slug + a placeholder table; wire to getCompany() once the API returns data.

export default function CompanyPage({ params }: { params: { slug: string } }) {
  const company = params.slug.replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold tracking-tight">{company}</h1>
      <p className="text-neutral-600">
        DOL-verified salary distribution. {/* TODO(frontend): TL;DR + sample size from API */}
      </p>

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
          <tr className="border-b border-neutral-100 text-neutral-400">
            <td className="py-2" colSpan={6}>
              No data yet — ingestion + normalization pending.
            </td>
          </tr>
        </tbody>
      </table>

      <p className="text-sm text-neutral-400">
        {/* TODO(frontend): link to the published cited.md page from published_pages */}
        Published brief (cited.md) link appears here once available.
      </p>
    </div>
  );
}
