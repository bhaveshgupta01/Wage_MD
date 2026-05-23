"""Gemini client — native function calling for agent loops, JSON output for normalization.

2.5 Pro for normalization (classification accuracy); 2.5 Flash for agent loops + reports.
Wraps calls in a `gemini.call` Lapdog span (model, prompt/completion tokens, cost).

TODO(core): implement gemini_call(messages, tools) returning a response object exposing
.is_final(), .content, and .tool_calls (name/args) as the agent loop expects.
"""
