<div align="center">

# NIS2PME

**NIS2 Cybersecurity for SMEs — A Platform for Self-Assessment & Compliance**

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-active-success.svg)](#project-status)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Vue.js 3](https://img.shields.io/badge/UI-Vue.js%203-42b883.svg?logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL%2016-336791.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Deploy-Docker-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com)

**[English](README.md)** · [Português 🇵🇹](README.pt-PT.md)

</div>

---

## What is NIS2PME?

**NIS2PME** is a multi-tenant **GRC (Governance, Risk & Compliance) SaaS platform** that helps Portuguese SMEs self-assess their compliance with the **NIS2 Directive** (transposed into Portuguese law by the *Regime Jurídico da Cibersegurança*, approved by *Decreto-Lei n.º 125/2025*) and the **QNRCS 2026** (Quadro Nacional de Referência para a Cibersegurança).

It is built on a **Universal Control Framework (UCF)** capable of representing any regulatory framework, instantiated here for the **107 controls** of the **QNRCS 2026**, based on *Regulamento n.º 756/2026* (22 June 2026).

The platform is offered under a **dual model**:

- **Managed service (SaaS)** — hosted and operated for you.
- **On-premises** — the open-source core, distributed as Docker images under the **AGPLv3** license, that you run on your own infrastructure.

This repository contains the **on-premises open-source core**.

---

## Key concepts

| Concept | What it does |
|---------|--------------|
| **Universal Control Framework (UCF)** | A generic model that can represent any normative framework. Loaded here with the 107 QNRCS 2026 controls; other frameworks can be added without code changes. |
| **Gated Maturity Model (GMM)** | Maturity is unlocked level-by-level: the next level only opens once the sub-requirements of the current level are met, scored with a **weighted compliance formula**. |
| **Prioritised action plan** | Generated from a 10-question diagnostic questionnaire mapped to the controls — it tells you **where to start**. |
| **Evidence management** | Upload and attach encrypted evidence files to each control to support your self-assessment. |

---

## Features

- 📊 **Maturity dashboard** with radar charts and weighted compliance scoring
- 🧭 **Guided setup wizard** where you choose your NIS2 classification (*important*/*essential*) and your QNRCS compliance level
- 🗂️ **Encrypted evidence** storage (Fernet) attached to controls
- 🚨 **Incident management** with the legal RJC deadlines (Arts. 42–44), on an append-only timeline: initial notification within 24h of confirming significance, update within 72h if needed, end-of-impact notification within 24h, final report within 30 working days and CNPD notification within 72h (GDPR)
- ✅ **Recurring compliance tasks**: a built-in catalogue of periodic obligations (access reviews, backup tests, annual training, exercises…) with due-date tracking
- 🎓 **Training records**, including the mandatory management-body training (Art. 20)
- 📄 **Policy & plan templates** (DOCX) ready to download and customise
- 📈 **Compliance reports**: gap analysis, executive summary, capability matrix and weekly compliance history
- 📑 **PDF reports** generated client-side
- 🔐 **Strong security**: Argon2id password hashing, JWT auth, **2FA/TOTP**, full **audit logging**
- 🌐 **Self-contained deployment**: PostgreSQL + FastAPI + nginx, secrets auto-generated on first boot

---

## Tech stack

- **Backend:** FastAPI (Python), SQLAlchemy + Alembic migrations
- **Frontend:** Vue.js 3, PrimeVue, Pinia, Vite, Chart.js
- **Database:** PostgreSQL 16
- **Security:** Fernet encryption, Argon2id, JWT, 2FA/TOTP
- **Delivery:** Docker images published on **GitHub Container Registry (GHCR)**

---

## Quick Start

> **Requirements:** a Linux server (Ubuntu 20.04+, Debian 11+, RHEL/Rocky 8+, Fedora, etc.) with **Docker Engine 20.10+** and **Docker Compose v2**. Minimum 2 vCPU / 2 GB RAM / 20 GB disk. Port **80/TCP** (and **443/TCP** for HTTPS).

### Option 1 — One-line install (easiest)

For users who just want it running. This downloads the installer, auto-detects your server IP, generates a secure database password, pulls the images from GHCR and starts everything:

```bash
curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/start_nis2pme.sh | bash
```

> 🔎 **Security tip:** piping a script straight into `bash` runs remote code on your server. If you prefer to read it first (recommended for any security-sensitive host):
> ```bash
> curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/start_nis2pme.sh -o start_nis2pme.sh
> less start_nis2pme.sh        # inspect it
> sh start_nis2pme.sh
> ```

When it finishes, open the URL it prints (e.g. `https://192.168.1.50`) in your browser to run the **setup wizard**.

> 🔄 **Updating from the web interface.** Run the installer as root on a server with systemd (`curl -fsSL … | sudo bash`) and it also installs the update agent, which powers the **Update** button in **Settings → Updates**. Without root or systemd the installation works the same, but that button does not; the installer tells you when that is the case. Use `--sem-agente` to skip the agent.

> ⚠️ **Installed between 11 October and 3 November 2026, or from tag `v0.4.1`? Check the update agent before your first click on Update.** The agent from that period validates the update with a pattern that GNU grep handles very badly: the first update can stall for about 15 minutes and take more than 1 GB of memory, and a small server may run out of memory. After that update the agent replaces itself and the problem is gone. To check (prints `1` if your agent is affected, `0` if not):
>
> ```sh
> grep -c '{1,8192}' /usr/local/lib/nis2pme/nis2pme-agente.sh
> ```
>
> If it prints `1`, put the current agent in place yourself — the same file the update would install:
>
> ```sh
> curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/v0.4.3/agente/nis2pme-agente.sh -o /tmp/nis2pme-agente.sh
> sha256sum /tmp/nis2pme-agente.sh   # must be 2560d385589fd0b3f0d1a4e2f9adb9b0944d80a1bcb27e568bbc76014e454bf5
> sudo install -m 755 /tmp/nis2pme-agente.sh /usr/local/lib/nis2pme/nis2pme-agente.sh
> ```

> ℹ️ **The one-liner runs without prompts.** Piped into `bash` it has no terminal, so it uses defaults: the language menu is skipped (**Portuguese**) and a **temporary self-signed certificate** is generated (your browser warns on the first visit — this is expected). To be prompted for the language and the TLS option (your own certificate / behind-a-proxy / self-signed), download and run it instead: `sh start_nis2pme.sh`. You can set or replace the certificate during the first-run setup wizard.

### Option 2 — Docker Compose (a bit more control)

For users who know a little Docker:

```bash
# 1. Get the compose file
curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/docker-compose.yml -o docker-compose.yml

# 2. Create a minimal .env
cat > .env <<'EOF'
APP_URL=https://YOUR_SERVER_IP
DB_PASSWORD=change-me-to-a-long-random-string
TLS_MODE=self-signed
EOF

# 3. Start (images are pulled from GHCR — no build needed)
docker compose up -d
```

> `TLS_MODE` can be `self-signed` (default — a temporary certificate is generated), `custom` (your own certificate + key — see [`.env.example`](.env.example)), or `proxy` (TLS terminated upstream by Cloudflare/Traefik/Nginx; in that case use `APP_URL=http://…`). A `./certs` folder is created automatically.

### Option 3 — Manual `docker run` / build from source

For advanced users. The published images are:

```
ghcr.io/nis2pme/backend:latest
ghcr.io/nis2pme/frontend:latest
```

To build the images yourself instead of pulling them, see [CONTRIBUTING.md](CONTRIBUTING.md) and `docker-compose.build.yml`.

---

## First access — Setup wizard

After the stack boots, open the printed URL. The wizard guides you through 5 steps:

1. **Company details** — name, sector, size (micro/small/medium/large), NIS2 classification (important/essential) and QNRCS compliance level (Basic/Substantial/High). The wizard pre-fills both from your sector, but the choice is yours.
2. **Administrator account** — name, email and password of the main admin user.
3. **Email (SMTP)** (optional) — outbound email for password reset; can be configured later.
4. **HTTPS** — review the active TLS certificate and keep it or upload/replace it with your own.
5. **Consents** — Terms & Conditions, Privacy Policy (GDPR), and the optional update check.

Mandatory two-factor authentication (TOTP) is then enrolled before you reach the platform.

You are then redirected to the **maturity dashboard**.

📘 Full operation, maintenance, backup and troubleshooting guide: **[MANUAL.md](MANUAL.md)**.

---

## Screenshots


| Maturity dashboard | Control assessment |
|--------------------|--------------------|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Assessment](docs/screenshots/assessment.png) |

---

## Configuration

Most settings are auto-generated on first boot and stored in Docker volumes. The values you may set in `.env` are `APP_URL`, `DB_PASSWORD` and `TLS_MODE` (plus the certificate paths when `TLS_MODE=custom`). Optional settings (custom ports, SMTP for password reset, domain/HTTPS) are documented in [`.env.example`](.env.example) and [MANUAL.md](MANUAL.md).

> ⚠️ **Back up the `nis2pme_pgdata` (database), `nis2pme_uploads` (evidence) and `nis2pme_data` (encryption secrets) volumes regularly.** Losing `nis2pme_data` means encrypted data can no longer be decrypted.

---

## Project status

NIS2PME is under **active development**. The QNRCS 2026 framework shipped here reflects the published *Regulamento n.º 756/2026* (22 June 2026), and will track any later amendments issued by CNCS.

---

## Contributing

Contributions are welcome! Please read **[CONTRIBUTING.md](CONTRIBUTING.md)** first. All contributors must sign the **[Contributor License Agreement (CLA)](CLA.md)** — this keeps the project sustainable by allowing the maintainer to offer commercial licenses while keeping the core open source.

---

## License

NIS2PME is **open source**, licensed under the **GNU Affero General Public License v3.0 (AGPLv3)** — see [LICENSE](LICENSE).

**What this means for you:**

- ✅ **You may use NIS2PME for your own organisation**, to run your own GRC/compliance program — on-premises.
- ✅ You may modify it and self-host it freely.
- 💼 **Want to host NIS2PME for third parties as a service without the AGPLv3 obligations?** That requires a **separate commercial license** — contact us (see below). The community edition stays free and open under AGPLv3.

> In short: build on it for yourself, freely. If you want to turn it into a closed commercial service for others, talk to us first.

---

## Support & contact

- 🐛 **Bugs & feature requests:** [GitHub Issues](https://github.com/nis2pme/platform/issues)
- 📧 **Commercial / private enquiries:** `contact@nis2pme.pt`

---

<div align="center">
<sub>NIS2PME — helping Portuguese SMEs reach NIS2 compliance.</sub>
</div>
