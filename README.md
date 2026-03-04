# ID-Networkers — Combined Lab 1

> **SQL Injection → LDAP Injection** — Chained Attack Simulation

---

## Overview

This lab simulates a realistic chained-attack scenario in which a student must:

1. **Phase 1 – SQL Injection:** Exploit a vulnerable staff-directory search to
   exfiltrate hidden LDAP configuration stored in an SQLite database.
2. **Phase 2 – LDAP Injection:** Use the intelligence from Phase 1 to bypass an
   LDAP-backed authentication portal and capture the flag.

The two services (Web App + OpenLDAP) run inside Docker containers on an
isolated network. Only the web interface is exposed to the host.

---

## Prerequisites

| Tool            | Minimum version |
| --------------- | --------------- |
| Docker          | 20.10+          |
| Docker Compose  | 2.x (v2 CLI)   |

---

## Quick Start

```bash
# 1. Clone / enter the project directory
cd id-networkers-combined-01   # or wherever you placed the files

# 2. Build and launch all services
docker compose up --build -d

# 3. Wait for the health-check to pass (~15-20 s)
docker compose ps          # STATUS should show "healthy" for openldap

# 4. Open the lab in your browser
open http://localhost:8080  # or xdg-open / start on Linux/Windows
```

> **Tip:** If the web app shows an *LDAP Error* on Phase 2 right after startup,
> wait a few more seconds for the OpenLDAP container to finish seeding.

---

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI — routes for both phases
│   ├── database.py        # SQLite setup & seeding
│   └── templates/
│       ├── base.html      # Shared layout (dark/terminal theme)
│       ├── index.html      # Landing page
│       ├── phase1.html     # Staff directory search (SQLi)
│       └── phase2.html     # LDAP login portal
├── ldap/
│   └── seed.ldif          # Bootstrap data for OpenLDAP
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── README.md              ← you are here
└── SOLUTION.md            # Full walkthrough (SPOILERS)
```

---

## Architecture

```
┌───────────────────────────────────────────────┐
│  Host machine                                 │
│                                               │
│   http://localhost:8080                        │
│         │                                     │
│  ┌──────▼──────────────────────────────────┐  │
│  │  lab-network (Docker bridge)            │  │
│  │                                         │  │
│  │   ┌──────────┐       ┌──────────────┐   │  │
│  │   │  web     │ ldap  │  openldap    │   │  │
│  │   │ (FastAPI)│──────▶│ (osixia/     │   │  │
│  │   │ :8000    │ :389  │  openldap)   │   │  │
│  │   │ + SQLite │       │              │   │  │
│  │   └──────────┘       └──────────────┘   │  │
│  │       ▲                                 │  │
│  │       │ exposed                         │  │
│  └───────┼─────────────────────────────────┘  │
│      port 8080                                │
└───────────────────────────────────────────────┘
```

- **OpenLDAP is NOT exposed** to the host. It is only reachable from the
  FastAPI container over the internal Docker network.
- The SQLite database lives inside the web container (ephemeral).

---

## Lab Instructions (Spoiler-Free)

### Phase 1 — Staff Directory

Navigate to the **Staff Directory Search** on the first page. The search
feature queries an SQLite database. Your goal is to discover what *else* is
stored in that database beyond the visible staff records.

**Skills tested:** SQL Injection (Union-based / Error-based), SQLite
enumeration.

### Phase 2 — Secure Internal Login

Using the intelligence you gathered, move to the **LDAP Authentication
Portal**. The login form checks credentials against an OpenLDAP server.
Your goal is to bypass authentication for the admin account and retrieve
the flag.

**Skills tested:** LDAP Injection (filter manipulation, wildcard /
presence filters).

---

## Cleanup

```bash
docker compose down -v
```

This removes all containers, networks, and anonymous volumes created by the lab.

---

## Troubleshooting

| Problem                                      | Fix                                                                         |
| -------------------------------------------- | --------------------------------------------------------------------------- |
| `LDAP Error: …` on Phase 2 right after boot  | Wait 15–20 s for OpenLDAP to finish initialising, then retry.               |
| Port 8080 already in use                     | Change the host port in `docker-compose.yml` → `ports: ["9090:8000"]`.      |
| LDIF not loading                             | Ensure `--copy-service` is present in the compose `command` field.           |
| Rebuilding from scratch                      | `docker compose down -v && docker compose up --build`                       |

---

## Credits

Developed for the **ID-Networkers Security Training Program**.

> ⚠ This lab is intentionally vulnerable. **Never** deploy it on a
> public-facing network or use its patterns in production code.
