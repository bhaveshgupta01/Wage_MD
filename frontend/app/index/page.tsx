// Lists all published cited.md pages. Cut candidate per SPEC.md if time-constrained.
// Skeleton renders a placeholder; wire to listPublished() once briefs are published.
export default function IndexPage() {
  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold tracking-tight">Published index</h1>
      <p className="text-neutral-600">Public, agent-discoverable salary briefs.</p>
      <ul className="text-sm text-neutral-400">
        <li>No briefs published yet — Investigator + Senso publishing pending.</li>
      </ul>
    </div>
  );
}
