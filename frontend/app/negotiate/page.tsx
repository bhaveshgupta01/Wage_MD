"use client";

import { useState } from "react";

// Calls the Counselor agent and renders its cited markdown report.
// Skeleton: form wired to local state; submit is a no-op until /negotiate returns reports.
export default function NegotiatePage() {
  const [submitted, setSubmitted] = useState(false);

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold tracking-tight">Negotiate</h1>
      <p className="text-neutral-600">
        Enter your offer. The Counselor agent gathers DOL evidence and returns a fully-cited
        recommendation.
      </p>

      <form
        className="grid max-w-xl grid-cols-2 gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          // TODO(frontend): postNegotiate(offer) and render the returned report.
          setSubmitted(true);
        }}
      >
        <input name="company" placeholder="Company (e.g. Anthropic)" className="rounded-md border border-neutral-300 px-3 py-2" />
        <input name="role_family" placeholder="Role (e.g. SWE)" className="rounded-md border border-neutral-300 px-3 py-2" />
        <input name="level" placeholder="Level (e.g. L5)" className="rounded-md border border-neutral-300 px-3 py-2" />
        <input name="location" placeholder="Location (e.g. San Francisco)" className="rounded-md border border-neutral-300 px-3 py-2" />
        <input name="base" placeholder="Base ($)" className="rounded-md border border-neutral-300 px-3 py-2" />
        <input name="yoe" placeholder="Years of experience" className="rounded-md border border-neutral-300 px-3 py-2" />
        <button type="submit" className="col-span-2 rounded-md bg-neutral-900 px-4 py-2 font-medium text-white">
          Generate report
        </button>
      </form>

      {submitted && (
        <p className="text-sm text-neutral-400">Counselor agent not wired yet (skeleton).</p>
      )}
    </div>
  );
}
