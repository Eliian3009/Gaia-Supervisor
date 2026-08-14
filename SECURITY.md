# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| `10.0.0-opal-gaiafinal` (current) | Yes |
| Older opal tags | Best effort |

## Reporting a vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

1. Use [GitHub Security Advisories](https://github.com/Eliian3009/Gaia-Supervisor/security/advisories/new) (preferred), or
2. Open a **private** discussion with the maintainer via GitHub.

Include: affected version, steps to reproduce, impact, and suggested fix if any.

We aim to acknowledge reports within 7 days.

## Trust=0 model

Gaia-Opal is designed **offline-first** with **Trust=0** by default:

- No outbound network, mail, or deploy action without explicit user confirmation.
- Secrets belong in `config/gaia.json` (gitignored) or the OS keychain — never in the repository.
- Placeholders like `REMPLIR_PAR_LA_CLE_OPENROUTER` are intentional; replace them locally only.

## Safe configuration

| File | Tracked in git? | Notes |
|------|-----------------|-------|
| `config/gaia.json` | No (gitignored) | Your live config |
| `config/gaia.json.example` | Yes | Template — copy and adapt |
| `.env` / `*.env` | No | Local overrides |

Before publishing forks or screenshots, verify you are not exposing API keys, OAuth tokens, or face enrollment data under `GAIA_BASE`.

## Dependencies

Report dependency vulnerabilities through the same private channel. Runtime deps are listed in `requirements.txt`; review before production use.
