"""GitHub Pages fallback publisher (used if the Senso pre-flight fails).

Writes each brief as /companies/{company}.md in a public repo (wage-md-index) served by
GitHub Pages — "another public destination" per the Senso prize wording. Same interface as
senso_client.publish so the Investigator is agnostic to the backend.

TODO(publishing): implement publish(company, content, citations) -> url.
"""
