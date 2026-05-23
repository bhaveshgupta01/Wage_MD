"""Lapdog tracing — the visible proof of agency in the demo.

Lapdog's local collector (http://localhost:8126) speaks the Datadog trace-agent
protocol (/v0.4/traces), so we emit spans with `ddtrace` and they show up in the
Lapdog dashboard (lapdog.datadoghq.com). Span names are chosen deliberately per SPEC:
  agent.{scout|investigator|counselor}.iteration, tool.{name}, gemini.call,
  clickhouse.query, nimble.fetch, senso.publish.

Everything degrades gracefully: if ddtrace can't import or the collector is down,
`span()` becomes a no-op and we still print an indented trace to the console so the
agent's decisions remain visible while recording.
"""
from __future__ import annotations

import os
import threading
from contextlib import contextmanager
from typing import Any, Iterator

from rich.console import Console

from .config import settings

_console = Console()
_depth = threading.local()


def _cur_depth() -> int:
    return getattr(_depth, "value", 0)


# --- ddtrace wiring (best-effort) ---------------------------------------------
_tracer = None
try:  # ddtrace >=3 moved tracer to ddtrace.trace
    os.environ.setdefault("DD_SERVICE", settings.dd_service)
    os.environ.setdefault("DD_ENV", settings.dd_env)
    os.environ.setdefault("DD_TRACE_AGENT_URL", settings.dd_trace_agent_url)
    os.environ.setdefault("DD_TRACE_ENABLED", "true")
    try:
        from ddtrace.trace import tracer as _tracer  # type: ignore
    except Exception:  # pragma: no cover - older ddtrace layout
        from ddtrace import tracer as _tracer  # type: ignore
except Exception:  # pragma: no cover
    _tracer = None


def tracing_active() -> bool:
    return _tracer is not None


@contextmanager
def span(name: str, **attrs: Any) -> Iterator[Any]:
    """Open a named span. Sets attrs as tags, prints an indented console trace,
    and (if ddtrace is live) emits to Lapdog. Set more tags on the yielded object
    via `.set_tag(k, v)` — works for both ddtrace spans and the no-op shim.
    """
    depth = _cur_depth()
    _console.print("  " * depth + f"[bold cyan]▸ {name}[/]" + _fmt(attrs))
    _depth.value = depth + 1
    try:
        if _tracer is not None:
            with _tracer.trace(name, service=settings.dd_service) as s:
                for k, v in attrs.items():
                    s.set_tag(k, _tagval(v))
                yield s
        else:
            yield _NoopSpan()
    finally:
        _depth.value = depth


class _NoopSpan:
    def set_tag(self, *_a: Any, **_k: Any) -> None:
        pass

    def set_tags(self, *_a: Any, **_k: Any) -> None:
        pass


def _tagval(v: Any) -> Any:
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)


def _fmt(attrs: dict[str, Any]) -> str:
    if not attrs:
        return ""
    inner = " ".join(f"{k}={str(v)[:60]}" for k, v in attrs.items())
    return f"  [dim]{inner}[/]"


def flush() -> None:
    """Force-flush buffered spans (call at the end of short-lived scripts)."""
    if _tracer is not None:
        try:
            _tracer.flush()  # type: ignore[attr-defined]
        except Exception:
            pass


def preflight() -> None:
    """Emit a test span tree and confirm the collector is reachable."""
    import httpx

    url = settings.dd_trace_agent_url.rstrip("/") + "/info"
    try:
        r = httpx.get(url, timeout=5.0)
        _console.print(f"[green]Lapdog collector reachable[/] ({url}) -> HTTP {r.status_code}")
    except Exception as e:  # pragma: no cover
        _console.print(f"[yellow]Lapdog collector not reachable at {url}: {e}[/]")
    with span("agent.preflight.iteration", note="lapdog test"):
        with span("tool.noop", arg="hello"):
            pass
    flush()
    _console.print("[green]Emitted test span tree (agent.preflight.iteration > tool.noop).[/]")


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="Lapdog pre-flight check")
    p.add_argument("--preflight", action="store_true")
    a = p.parse_args()
    preflight() if a.preflight else p.print_help()
