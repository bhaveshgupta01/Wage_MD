"""Lapdog (Datadog LLM tracing) setup.

Lapdog installs via `brew install datadog/lapdog/lapdog`, runs as `lapdog python ...`,
and reads from localhost:8126; dashboard at https://lapdog.datadoghq.com. This module
initializes tracing and exposes a `span(name, **attrs)` context manager used everywhere.

Required spans (name deliberately — the trace tree is our proof of agency):
  agent.scout.iteration / agent.investigator.iteration / agent.counselor.iteration,
  tool.{tool_name}, gemini.call, clickhouse.query, nimble.fetch, senso.publish.

TODO(core): wire the tracer/exporter and implement span().
"""
import argparse


def preflight() -> None:
    """Emit a trivial test span and confirm the collector at localhost:8126 is reachable."""
    raise NotImplementedError("Lapdog wiring not implemented in skeleton")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lapdog pre-flight check")
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    preflight() if args.preflight else parser.print_help()
