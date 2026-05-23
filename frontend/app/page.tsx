import SearchBar from "@/components/SearchBar";

export default function Home() {
  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-col gap-3">
        <h1 className="text-3xl font-semibold tracking-tight">
          The salary index built from federal filings.
        </h1>
        <p className="max-w-2xl text-neutral-600">
          Glassdoor is rumor. Levels.fyi is crowdsourced. The US Department of Labor has the
          real numbers — every H1B sponsor must legally disclose actual salaries by job title.
          WAGE.md normalizes ~2.5M filings into a public, citable index.
        </p>
      </div>
      <SearchBar />
      <p className="text-sm text-neutral-400">
        {/* TODO(frontend): replace with live published-company count from /index */}
        Search any of 50 companies. Every number cites a DOL case number.
      </p>
    </div>
  );
}
