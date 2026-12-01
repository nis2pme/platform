<div align="center">

# NIS2PME

**Cibersegurança NIS2 nas PME — Plataforma de Apoio à Autoavaliação e Conformidade**

[![Licença: AGPL v3](https://img.shields.io/badge/Licen%C3%A7a-AGPL%20v3-blue.svg)](LICENSE)
[![Estado](https://img.shields.io/badge/estado-ativo-success.svg)](#estado-do-projeto)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Vue.js 3](https://img.shields.io/badge/UI-Vue.js%203-42b883.svg?logo=vuedotjs&logoColor=white)](https://vuejs.org)
[![PostgreSQL](https://img.shields.io/badge/BD-PostgreSQL%2016-336791.svg?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Docker](https://img.shields.io/badge/Deploy-Docker-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com)

[English](README.md) · **[Português 🇵🇹](README.pt-PT.md)**

</div>

---

## O que é o NIS2PME?

O **NIS2PME** é uma plataforma **SaaS multi-tenant de GRC** (*Governance, Risk & Compliance*) que ajuda as **PME portuguesas** a autoavaliar a conformidade com a **Diretiva NIS2** (transposta pelo *Regime Jurídico da Cibersegurança*, aprovado pelo *Decreto-Lei n.º 125/2025*) e o **QNRCS 2026** (Quadro Nacional de Referência para a Cibersegurança).

Assenta num **Universal Control Framework (UCF)** capaz de representar qualquer quadro normativo, aqui instanciado para os **107 controlos** do **QNRCS 2026**, com base no *Regulamento n.º 756/2026* (de 22 de junho de 2026).

A plataforma é oferecida num **modelo dual**:

- **Serviço gerido (SaaS)** — alojado e operado por nós.
- **Instalação local (on-premises)** — o núcleo open source, distribuído como imagens Docker sob a licença **AGPLv3**, que corre na tua própria infraestrutura.

Este repositório contém o **núcleo open source on-premises**.

---

## Conceitos-chave

| Conceito | O que faz |
|----------|-----------|
| **Universal Control Framework (UCF)** | Um modelo genérico que representa qualquer quadro normativo. Carregado aqui com os 107 controlos do QNRCS 2026; outros frameworks podem ser adicionados sem alterar código. |
| **Gated Maturity Model (GMM)** | A maturidade é desbloqueada nível a nível: o nível seguinte só abre quando os sub-requisitos do nível atual estão cumpridos, com uma **fórmula de conformidade ponderada**. |
| **Plano de ações prioritárias** | Gerado a partir de um questionário de diagnóstico de 10 perguntas mapeado aos controlos — indica **por onde começar**. |
| **Gestão de evidências** | Carrega e associa ficheiros de evidência cifrados a cada controlo, para suportar a autoavaliação. |

---

## Funcionalidades

- 📊 **Dashboard de maturidade** com gráficos radar e pontuação de conformidade ponderada
- 🧭 **Assistente de configuração guiado** onde escolhes a classificação NIS2 (*importante*/*essencial*) e o nível de conformidade QNRCS
- 🗂️ Armazenamento de **evidências cifradas** (Fernet) associadas aos controlos
- 🚨 **Gestão de incidentes** com os prazos legais do RJC (arts. 42.º–44.º), numa linha temporal append-only: notificação inicial até 24h após a confirmação de significância, atualização até 72h se necessária, notificação de fim de impacto até 24h, relatório final até 30 dias úteis e notificação à CNPD até 72h (RGPD)
- ✅ **Tarefas de conformidade recorrentes**: catálogo de obrigações periódicas (revisão de acessos, testes de backup, formação anual, exercícios…) com acompanhamento de prazos
- 🎓 **Registo de formação**, incluindo a formação obrigatória do órgão de gestão (Art. 20)
- 📄 **Modelos de políticas e planos** (DOCX) prontos a descarregar e personalizar
- 📈 **Relatórios de conformidade**: gap analysis, resumo executivo, matriz de capacidades e histórico semanal de conformidade
- 📑 **Relatórios PDF** gerados no cliente
- 🔐 **Segurança forte**: hashing de passwords com Argon2id, autenticação JWT, **2FA/TOTP** e **registo de auditoria** completo
- 🌐 **Deploy autossuficiente**: PostgreSQL + FastAPI + nginx, com secrets gerados automaticamente no primeiro arranque

---

## Stack tecnológica

- **Backend:** FastAPI (Python), SQLAlchemy + migrações Alembic
- **Frontend:** Vue.js 3, PrimeVue, Pinia, Vite, Chart.js
- **Base de dados:** PostgreSQL 16
- **Segurança:** cifra Fernet, Argon2id, JWT, 2FA/TOTP
- **Distribuição:** imagens Docker publicadas no **GitHub Container Registry (GHCR)**

---

## Arranque rápido

> **Requisitos:** um servidor Linux (Ubuntu 20.04+, Debian 11+, RHEL/Rocky 8+, Fedora, etc.) com **Docker Engine 20.10+** e **Docker Compose v2**. Mínimo 2 vCPU / 2 GB RAM / 20 GB disco. Porta **80/TCP** (e **443/TCP** para HTTPS).

### Opção 1 — Instalação numa linha (mais fácil)

Para quem só quer pôr a funcionar. Descarrega o instalador, deteta automaticamente o IP do servidor, gera uma password segura para a base de dados, puxa as imagens do GHCR e arranca tudo:

```bash
curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/start_nis2pme.sh | bash
```

> 🔎 **Dica de segurança:** enviar um script diretamente para o `bash` executa código remoto no teu servidor. Se preferires lê-lo primeiro (recomendado em qualquer máquina sensível):
> ```bash
> curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/start_nis2pme.sh -o start_nis2pme.sh
> less start_nis2pme.sh        # inspecionar
> sh start_nis2pme.sh
> ```

No fim, abre no browser o URL que aparece (ex.: `https://192.168.1.50`) para correr o **assistente de configuração**.

> 🔄 **Atualizar pelo interface.** Corre o instalador como root num servidor com systemd (`curl -fsSL … | sudo bash`) e ele instala também o agente de atualização, que faz funcionar o botão **Atualizar** em **Definições → Atualizações**. Sem root ou sem systemd a instalação funciona na mesma, mas esse botão não; o instalador avisa quando é o caso. Usa `--sem-agente` para não o instalar.

> ⚠️ **Instalaste entre 11 de outubro e 3 de novembro de 2026, ou a partir da tag `v0.4.1`? Confirma o agente de atualização antes de carregares em Atualizar pela primeira vez.** O agente dessa altura valida a atualização com um padrão que o GNU grep trata muito mal: a primeira atualização pode ficar parada cerca de 15 minutos e ocupar mais de 1 GB de memória, e um servidor pequeno pode ficar sem memória. Depois dessa atualização o agente substitui-se a si próprio e o problema desaparece. Para confirmar (mostra `1` se o teu agente é afetado, `0` se não é):
>
> ```sh
> grep -c '{1,8192}' /usr/local/lib/nis2pme/nis2pme-agente.sh
> ```
>
> Se mostrar `1`, põe tu o agente atual no lugar — o mesmo ficheiro que a atualização instalaria:
>
> ```sh
> curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/v0.4.3/agente/nis2pme-agente.sh -o /tmp/nis2pme-agente.sh
> sha256sum /tmp/nis2pme-agente.sh   # tem de dar 2560d385589fd0b3f0d1a4e2f9adb9b0944d80a1bcb27e568bbc76014e454bf5
> sudo install -m 755 /tmp/nis2pme-agente.sh /usr/local/lib/nis2pme/nis2pme-agente.sh
> ```

> ℹ️ **O one-liner corre sem perguntas.** Ao ser enviado para o `bash` não tem terminal, por isso usa defaults: o menu de idioma é saltado (**Português**) e é gerado um **certificado temporário self-signed** (o browser avisa na 1.ª visita — é normal). Para escolheres o idioma e o modo TLS (certificado próprio / atrás de proxy / self-signed), descarrega e corre antes: `sh start_nis2pme.sh`. Podes definir ou substituir o certificado no assistente de primeira configuração.

### Opção 2 — Docker Compose (um pouco mais de controlo)

Para quem percebe um pouco de Docker:

```bash
# 1. Obter o ficheiro compose
curl -fsSL https://raw.githubusercontent.com/nis2pme/platform/main/docker-compose.yml -o docker-compose.yml

# 2. Criar um .env mínimo
cat > .env <<'EOF'
APP_URL=https://IP_DO_TEU_SERVIDOR
DB_PASSWORD=mudar-para-uma-string-longa-aleatoria
TLS_MODE=self-signed
EOF

# 3. Arrancar (as imagens são puxadas do GHCR — sem build)
docker compose up -d
```

> O `TLS_MODE` pode ser `self-signed` (default — gera um certificado temporário), `custom` (o teu certificado + chave — ver [`.env.example`](.env.example)), ou `proxy` (TLS terminado a montante por Cloudflare/Traefik/Nginx; nesse caso usa `APP_URL=http://…`). A pasta `./certs` é criada automaticamente.

### Opção 3 — `docker run` manual / build a partir do código

Para utilizadores avançados. As imagens publicadas são:

```
ghcr.io/nis2pme/backend:latest
ghcr.io/nis2pme/frontend:latest
```

Para construíres as imagens tu próprio em vez de as puxar, vê o [CONTRIBUTING.md](CONTRIBUTING.md) e o `docker-compose.build.yml`.

---

## Primeiro acesso — Assistente de configuração

Após o arranque, abre o URL indicado. O assistente guia-te em 5 passos:

1. **Dados da empresa** — nome, sector, dimensão (micro/pequena/média/grande), classificação NIS2 (importante/essencial) e nível de conformidade QNRCS (Básico/Substancial/Elevado). O assistente pré-preenche ambos a partir do sector, mas a escolha é tua.
2. **Conta de administrador** — nome, email e password do utilizador administrador principal.
3. **Email (SMTP)** (opcional) — envio de email para reposição de password; pode ser configurado mais tarde.
4. **HTTPS** — revisão do certificado TLS ativo e opção de o manter ou carregar/substituir pelo teu próprio.
5. **Consentimentos** — Termos e Condições, Política de Privacidade (RGPD) e a verificação de atualizações (opcional).

A autenticação de dois fatores (TOTP), obrigatória, é depois enrolada antes de chegares à plataforma.

És depois redirecionado para o **dashboard de maturidade**.

📘 Guia completo de operação, manutenção, backups e troubleshooting: **[MANUAL.pt-PT.md](MANUAL.pt-PT.md)**.

---

## Capturas de ecrã


| Dashboard de maturidade | Avaliação de controlo |
|-------------------------|-----------------------|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Avaliação](docs/screenshots/assessment.png) |

---

## Configuração

A maioria das definições é gerada automaticamente no primeiro arranque e guardada em volumes Docker. Os valores que podes definir no `.env` são `APP_URL`, `DB_PASSWORD` e `TLS_MODE` (e os caminhos do certificado quando `TLS_MODE=custom`). As definições opcionais (portos personalizados, SMTP para reset de password, domínio/HTTPS) estão documentadas no [`.env.example`](.env.example) e no [MANUAL.pt-PT.md](MANUAL.pt-PT.md).

> ⚠️ **Faz backup regular dos volumes `nis2pme_pgdata` (base de dados), `nis2pme_uploads` (evidências) e `nis2pme_data` (secrets de cifra).** Perder o `nis2pme_data` significa que os dados cifrados deixam de poder ser decifrados.

---

## Estado do projeto

O NIS2PME está em **desenvolvimento ativo**. O framework QNRCS 2026 aqui incluído reflete o *Regulamento n.º 756/2026* (de 22 de junho de 2026) já publicado; será atualizado caso o CNCS emita alterações posteriores.

---

## Contribuir

Contribuições são bem-vindas! Lê primeiro o **[CONTRIBUTING.md](CONTRIBUTING.md)**. Todos os contribuidores têm de assinar o **[Contributor License Agreement (CLA)](CLA.md)** — isto mantém o projeto sustentável, ao permitir que o autor ofereça licenças comerciais mantendo o núcleo open source.

---

## Licença

O NIS2PME é **open source**, licenciado sob a **GNU Affero General Public License v3.0 (AGPLv3)** — ver [LICENSE](LICENSE).

**O que isto significa para ti:**

- ✅ **Podes usar o NIS2PME na tua própria organização**, para gerir o teu próprio programa de GRC/conformidade — on-premises.
- ✅ Podes modificá-lo e alojá-lo livremente para uso próprio.
- 💼 **Queres alojar o NIS2PME para terceiros como serviço, sem as obrigações da AGPLv3?** Isso requer uma **licença comercial separada** — contacta-nos (ver abaixo). A edição comunitária mantém-se gratuita e aberta sob AGPLv3.

> Em resumo: constrói sobre ele para ti, à vontade. Se quiseres transformá-lo num serviço comercial fechado para terceiros, fala connosco primeiro.

---

## Suporte e contacto

- 🐛 **Bugs e sugestões:** [GitHub Issues](https://github.com/nis2pme/platform/issues)
- 📧 **Assuntos comerciais / privados:** `contact@nis2pme.pt`

---

<div align="center">
<sub>NIS2PME — a ajudar as PME portuguesas a alcançar a conformidade NIS2.</sub>
</div>
