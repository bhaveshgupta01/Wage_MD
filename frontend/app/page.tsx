import Link from "next/link";
import SearchBar from "@/components/SearchBar";
import { getCompanies, getHealth, listPublished } from "@/lib/api";

export const dynamic = "force-dynamic"; // live stats at request time

const AGENTS = [
  {
    name: "Scout",
    tagline: "keeps the corpus fresh",
    body: "Decides which source to poll next — DOL FLAG, state WARN portals — weighing staleness against how likely new data is, then validates and commits it and flags anomalies.",
  },
  {
    name: "Investigator",
    tagline: "decides what to republish",
    body: "When an anomaly appears (a mass layoff, a wage shift), it verifies the event against the data, decides if it's real and material, and only then regenerates and republishes the company's brief.",
  },
  {
    name: "Counselor",
    tagline: "builds your case",
    body: "Given your offer, it gathers DOL evidence — broadening on thin samples, pulling peers, checking layoffs — until confident, then writes a negotiation report where every number cites a federal case.",
  },
];

const PIPELINE = [
  ["Nimble", "fetches the bot-blocked DOL & state files"],
  ["ClickHouse", "sub-100ms percentile queries over the filings"],
  ["Gemini", "normalizes titles + drives the 3 agents"],
  ["Senso", "publishes the public briefs to cited.md"],
  ["Lapdog", "traces every agent decision"],
];

function Stat({ value, label }: { value: string; label: string }) {
  return (
    <div className="flex flex-col">
      <span className="text-3xl font-semibold tracking-tight">{value}</span>
      <span className="text-sm text-neutral-500">{label}</span>
    </div>
  );
}

export default async function Home() {
  let filings = "13,435";
  let companies = "10+";
  let published = "10";
  try {
    const [h, c, p] = await Promise.all([getHealth(), getCompanies(), listPublished()]);
    if (h?.filings) filings = h.filings.toLocaleString();
    if (c?.companies?.length) companies = String(c.companies.length);
    if (p?.pages?.length) published = String(p.pages.length);
  } catch {
    /* API may be down — fall back to baseline numbers */
  }

  return (
    <div className="flex flex-col gap-20">
      {/* 1 — Hero */}
      <section className="flex flex-col gap-6">
        <p className="text-sm font-medium uppercase tracking-wider text-neutral-400">
          The salary index built from federal filings
        </p>
        <h1 className="text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
          The government already knows what tech pays.
          <br />
          <span className="text-neutral-500">WAGE.md makes it agent-discoverable.</span>
        </h1>
        <p className="max-w-2xl text-lg text-neutral-600">
          Every company sponsoring an H-1B or green card must legally disclose its actual salaries
          by job title to the US Department of Labor. WAGE.md ingests those disclosures, normalizes
          them, and lets three autonomous agents investigate and publish a public, cited salary index.
        </p>
        <SearchBar />
        <div className="mt-2 flex flex-wrap gap-10">
          <Stat value={filings} label="DOL filings ingested" />
          <Stat value={companies} label="companies covered" />
          <Stat value={published} label="briefs live on cited.md" />
          <Stat value="100%" label="numbers cited to a case #" />
        </div>
      </section>

      {/* 2 — The problem */}
      <section className="flex flex-col gap-5 border-t border-neutral-200 pt-10">
        <h2 className="text-2xl font-semibold tracking-tight">Everyone trusts the wrong data</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-lg border border-neutral-200 p-4">
            <div className="font-medium">Glassdoor</div>
            <p className="mt-1 text-sm text-neutral-600">Rumor. Self-reported, unverifiable, gameable.</p>
          </div>
          <div className="rounded-lg border border-neutral-200 p-4">
            <div className="font-medium">Levels.fyi</div>
            <p className="mt-1 text-sm text-neutral-600">Crowdsourced. Better, but sparse and still self-reported.</p>
          </div>
          <div className="rounded-lg border border-neutral-900 bg-neutral-900 p-4 text-white">
            <div className="font-medium">DOL filings</div>
            <p className="mt-1 text-sm text-neutral-300">Federally verified. Real offered wages, by title, with a case number.</p>
          </div>
        </div>
        <p className="max-w-2xl text-neutral-600">
          The catch: the files are enormous, bot-blocked, and almost nobody reads them. So workers
          negotiate against rumor and leave real money on the table.
        </p>
      </section>

      {/* 3 — The three agents */}
      <section className="flex flex-col gap-5 border-t border-neutral-200 pt-10">
        <h2 className="text-2xl font-semibold tracking-tight">Three agents, not a pipeline</h2>
        <p className="max-w-2xl text-neutral-600">
          Each agent runs an observe → decide → act loop with Gemini function calling. They choose
          their own tools based on what they see — and every choice is traced.
        </p>
        <div className="grid gap-4 sm:grid-cols-3">
          {AGENTS.map((a) => (
            <div key={a.name} className="flex flex-col gap-2 rounded-lg border border-neutral-200 p-5">
              <div className="text-lg font-semibold">{a.name}</div>
              <div className="text-sm font-medium text-neutral-500">{a.tagline}</div>
              <p className="text-sm text-neutral-600">{a.body}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 4 — How it works */}
      <section className="flex flex-col gap-5 border-t border-neutral-200 pt-10">
        <h2 className="text-2xl font-semibold tracking-tight">How it works</h2>
        <ol className="flex flex-col gap-3">
          {PIPELINE.map(([tool, what], i) => (
            <li key={tool} className="flex items-baseline gap-3">
              <span className="text-sm tabular-nums text-neutral-400">{i + 1}</span>
              <span className="w-28 shrink-0 font-medium">{tool}</span>
              <span className="text-neutral-600">{what}</span>
            </li>
          ))}
        </ol>
        <p className="max-w-2xl text-sm text-neutral-500">
          Ask about a company we haven&apos;t loaded and the Counselor fetches it on the fly — it
          resolves the real DOL employer name, pulls the filings, and answers. A self-extending corpus.
        </p>
      </section>

      {/* 5 — See it */}
      <section className="flex flex-col gap-5 border-t border-neutral-200 pt-10">
        <h2 className="text-2xl font-semibold tracking-tight">See it</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          <Link href="/negotiate" className="rounded-lg border border-neutral-200 p-5 hover:border-neutral-900">
            <div className="font-medium">Run the Counselor →</div>
            <p className="mt-1 text-sm text-neutral-600">Enter an offer; watch the agent gather evidence and write a cited report.</p>
          </Link>
          <Link href="/company/anthropic" className="rounded-lg border border-neutral-200 p-5 hover:border-neutral-900">
            <div className="font-medium">Browse a company →</div>
            <p className="mt-1 text-sm text-neutral-600">Percentile tables by role and level, straight from the filings.</p>
          </Link>
          <Link href="/briefs" className="rounded-lg border border-neutral-200 p-5 hover:border-neutral-900">
            <div className="font-medium">The public index →</div>
            <p className="mt-1 text-sm text-neutral-600">Every published brief, live and agent-discoverable on cited.md.</p>
          </Link>
        </div>
      </section>

      {/* 6 — Tools */}
      <section className="flex flex-col gap-3 border-t border-neutral-200 pt-10">
        <p className="text-sm text-neutral-400">Built with</p>
        <div className="flex flex-wrap gap-2">
          {["Nimble", "ClickHouse", "Senso", "Lapdog", "Gemini"].map((t) => (
            <span key={t} className="rounded-full border border-neutral-300 px-3 py-1 text-sm">{t}</span>
          ))}
        </div>
      </section>
    </div>
  );
}
