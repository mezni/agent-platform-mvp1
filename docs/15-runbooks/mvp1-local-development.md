# MVP1 — Local Development

**Project:** agent-platform  
**Increment:** MVP1-01 — Project Foundation  
**Version:** 0.1.0  
**Status:** Initial implementation

## 1. Overview

The local development environment contains:

- FastAPI backend.
- React and TypeScript frontend.
- PostgreSQL platform database.
- Docker Compose infrastructure.
- uv-managed Python workspace.
- pnpm-managed frontend workspace.

The platform infrastructure is isolated from the MVP0 insurance-demo environment.

## 2. Prerequisites

- Linux
- Python 3.12+
- uv
- Node.js 20+
- pnpm
- Docker Engine
- Docker Compose

## 3. Configuration

Create `.env` from `.env.example` if it does not exist.

Configure:

- PLATFORM_POSTGRES_DB
- PLATFORM_POSTGRES_USER
- PLATFORM_POSTGRES_PASSWORD
- PLATFORM_POSTGRES_PORT
- PLATFORM_DATABASE_URL

Never commit `.env`.

## 4. Install dependencies

From the repository root:

```bash
uv lock
uv sync
pnpm install
