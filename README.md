<p align="center">
  <img src="docs/assets/logo.jpg" alt="TrueRole logo: the letters T and R" width="160">
</p>

# TrueRole

Verified tech **jobs, internships and hackathons** for Newton School of Technology students, in one place.

An automated engine collects listings from allowed sources (Greenhouse, Lever, Ashby, hackathon platforms, admin imports), then validates, de-duplicates and expires them. Students build a profile, get a ranked feed of opportunities they're eligible for, apply on the official site and track every application.

## Docs

| Doc | Read it for |
|---|---|
| [docs/PLAN.md](docs/PLAN.md) | What we're building, each dev's role, the week-by-week timeline to 20 Jan |
| [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) | How we work: branches, commits, PRs, reviews, ownership |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Stack, repo layout, data flow, data model, API contract |
| [Dev 1](docs/DEV1_IMPLEMENTATION_PLAN.md) · [Dev 2](docs/DEV2_IMPLEMENTATION_PLAN.md) · [Dev 3](docs/DEV3_IMPLEMENTATION_PLAN.md) plans | Each developer's own plan: what they own, the order of their PRs, what they need from the others |
| [team-context/](team-context/README.md) | What actually happened: status of each area, decisions, mistakes |

## Quick start

Requires Python 3.12+, Node 20+, Docker.

```bash
cp .env.example backend/.env
cp .env.example web/.env.local
make setup    # install backend + web deps
make db       # start Postgres
make migrate  # create tables
make api      # http://localhost:8000/docs
make web      # http://localhost:3000
```

Before every PR: `make lint && make test`.

## Repo layout

```
backend/   FastAPI API + engine (collectors, pipeline, jobs)
web/       Next.js app for students and admins
docs/      Plan, contributing guide, architecture
```
