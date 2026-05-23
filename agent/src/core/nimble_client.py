"""Nimble scraping client.

Fetches from sources designed to resist scraping (WARN portals, career pages) and
downloads DOL FLAG files. Wraps requests in a `nimble.fetch` Lapdog span
(source, status_code, bytes).

TODO(core): implement fetch(url/source, **opts) using Nimble credentials from settings.
"""
