"""QNRCS alinhado com o Regulamento n.º 756/2026 (textos oficiais e checklists revistos).

Esquema:
- `control_locales.official_description`: a descrição do controlo no texto normativo.
- `maturity_level_locales.criteria`: o critério de verificação de cada nível.
Uma instalação nova já recebe as colunas dos modelos; aqui só se acrescentam as que faltam.

Dados (só numa instalação que já tem o catálogo; numa nova, o seed importa a definição
da imagem):
1. Reimporta a definição nova (frameworks/qnrcs-2026-s, na imagem): textos oficiais em
   todos os controlos, sub-requisitos novos e a ordem nova dos que ficam.
2. Apaga os sub-requisitos que saíram do checklist, com os checks das empresas. Um item
   que mudou de sentido saiu e entrou outro, com código novo: nenhum check antigo fica
   preso a uma obrigação diferente.
3. Recalcula o nível dos controlos afetados.
4. Um controlo «Implementado» ou «Aprovado» cujo nível estava completo no mínimo que o
   perfil da empresa exige, e deixou de estar, passa a «Em progresso». A aprovação é
   limpa e a transição fica no histórico com a origem «sistema». «Não aplicável» não se
   toca; as evidências ficam.
5. Notifica os administradores da empresa e o implementador do controlo.

Idempotente: correr outra vez não muda nada.

Revision ID: 039_qnrcs_reg756
Revises: 038_parecer_consultoria
Create Date: 2026-11-30
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "039_qnrcs_reg756"
down_revision: Union[str, None] = "038_parecer_consultoria"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

REGISTRY_ID = "qnrcs-2026-s"
NOTIF_CODIGO = "controlo.requisitos_revistos"

# Sub-requisitos que saem do checklist (com os checks das empresas).
REMOVIDOS = [
    "GR.CA-5.SR-009", "GR.CA-5.SR-010", "GR.CO-4.SR-004", "GR.PP-3.SR-004",
    "GR.PP-3.SR-005", "ID.GA-1.SR-007", "ID.GA-1.SR-008", "ID.GA-2.SR-008",
    "ID.MC-2.SR-002", "PR.RI-1.SR-014", "PR.RI-1.SR-015", "PR.RI-4.SR-003",
    "PR.SP-2.SR-005",
]
# Sub-requisitos novos (entram pela reimportação; aqui só para confirmar).
NOVOS = [
    "DE.MC-7.SR-009", "GR.CA-5.SR-011", "GR.CA-7.SR-014", "GR.CO-5.SR-012",
    "GR.CO-5.SR-013", "GR.CO-6.SR-006", "GR.FR-3.SR-007", "GR.PP-1.SR-009",
    "GR.PP-2.SR-006", "GR.PP-3.SR-006", "GR.PP-3.SR-007", "ID.AR-1.SR-015",
    "ID.AR-5.SR-011", "ID.GA-5.SR-005", "ID.GA-7.SR-011", "ID.GA-7.SR-012",
    "ID.MC-2.SR-006", "PR.GA-3.SR-013", "PR.GA-3.SR-014", "PR.GA-3.SR-015",
    "PR.GA-5.SR-015", "PR.GA-5.SR-016", "PR.RI-1.SR-016", "PR.RI-4.SR-005",
    "PR.SD-5.SR-014", "PR.SP-2.SR-013", "PR.SP-2.SR-014", "PR.SP-3.SR-006",
    "RS.MI-1.SR-005",
]
# Controlos cujo checklist mudou.
AFETADOS = [
    "DE.MC-7", "GR.CA-5", "GR.CA-7", "GR.CO-4", "GR.CO-5", "GR.CO-6", "GR.FR-3", "GR.GR-5",
    "GR.PP-1", "GR.PP-2", "GR.PP-3", "ID.AR-1", "ID.AR-5", "ID.AR-7", "ID.GA-1", "ID.GA-2",
    "ID.GA-5", "ID.GA-7", "ID.MC-2", "PR.GA-3", "PR.GA-5", "PR.GA-6", "PR.RI-1", "PR.RI-4",
    "PR.SD-5", "PR.SP-2", "PR.SP-3", "RS.MI-1",
]


def _colunas(tabela: str) -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(tabela)}


def _framework_dir():
    """A pasta qnrcs-2026-s: FRAMEWORKS_DIR (imagem) ou a árvore do repositório."""
    import os
    from pathlib import Path

    v = os.environ.get("FRAMEWORKS_DIR")
    if v and (Path(v) / REGISTRY_ID / "framework.json").exists():
        return Path(v) / REGISTRY_ID
    for parent in Path(__file__).resolve().parents:
        cand = parent / "frameworks" / REGISTRY_ID / "framework.json"
        if cand.exists():
            return cand.parent
    raise RuntimeError(f"Diretório do framework '{REGISTRY_ID}' não encontrado.")


def _definicao():
    import json

    base = _framework_dir()
    data = json.loads((base / "framework.json").read_text(encoding="utf-8"))
    manifest = {k: v for k, v in data.items() if k not in ("profiles", "domains")}
    structure = {"domains": data.get("domains", [])}
    profiles = {"profiles": data["profiles"]} if data.get("profiles") else None
    locales = {
        lf.stem: json.loads(lf.read_text(encoding="utf-8"))
        for lf in sorted((base / "locales").glob("*.json"))
    }
    codigos = {
        sr["code"]
        for d in data["domains"] for s in d["subdomains"] for c in s["controls"]
        for sr in c["sub_requirements"]
    }
    return manifest, structure, profiles, locales, codigos


def apply_upgrade(db) -> dict:
    """Aplica a atualização a uma sessão de BD. Idempotente. Devolve estatísticas."""
    from sqlmodel import select

    from app.auth.models import RoleUtilizador, Utilizador
    from app.controlos import historico
    from app.controlos.models import OrigemTransicao
    from app.controlos.service import _recalcular_nivel
    from app.empresas.models import Empresa
    from app.frameworks import update_ops
    from app.frameworks.import_service import importar_framework
    from app.frameworks.models import ControloEmpresaV2, Framework, SubRequirement
    from app.frameworks.runtime import invalidar_cache_framework, load_thresholds_map
    from app.notificacoes.service import criar_notificacao
    from app.shared.enums import EstadoControlo

    stats = {"aplicado": False, "removidos": 0, "rebaixados": 0, "notificacoes": 0}
    framework = db.exec(select(Framework).where(Framework.registry_id == REGISTRY_ID)).first()
    if framework is None:
        return stats

    manifest, structure, profiles, locales, codigos = _definicao()
    em_falta = [c for c in NOVOS if c not in codigos] + [c for c in REMOVIDOS if c in codigos]
    if em_falta:
        raise RuntimeError(f"A definição na imagem não corresponde a esta migração: {em_falta}")

    controlos = update_ops.controls_por_codigo(db, framework, AFETADOS)
    ces = db.exec(
        select(ControloEmpresaV2, Empresa)
        .join(Empresa, Empresa.id == ControloEmpresaV2.empresa_id)
        .where(
            ControloEmpresaV2.control_id.in_([c.id for c in controlos.values()]),
            Empresa.deleted_at.is_(None),
        )
    ).all()
    nivel_antes = {ce.id: ce.nivel_maturidade_atual or 0 for ce, _ in ces}

    # 1. Reimportação da definição nova.
    importar_framework(db, manifest, structure, profiles, locales)

    # 2. Sub-requisitos que saíram (com os checks e o locale).
    por_controlo = {c.id: c for c in controlos.values()}
    for sr in db.exec(
        select(SubRequirement).where(
            SubRequirement.control_id.in_(list(por_controlo)),
            SubRequirement.code.in_(REMOVIDOS),
        )
    ).all():
        update_ops._apagar_sr(db, sr)
        stats["removidos"] += 1
    db.commit()

    # 3 e 4. Nível recalculado e estado que desce quando o mínimo exigido deixa de estar completo.
    limiares: dict = {}
    for ce, empresa in ces:
        control = por_controlo[ce.control_id]
        _recalcular_nivel(db, ce, control, empresa, framework)
        if ce.estado not in (EstadoControlo.IMPLEMENTADO, EstadoControlo.APROVADO):
            continue
        if empresa.id not in limiares:
            limiares[empresa.id] = load_thresholds_map(db, framework, empresa)
        minimo = limiares[empresa.id].get(ce.control_id)
        if not minimo or not (nivel_antes[ce.id] >= minimo > (ce.nivel_maturidade_atual or 0)):
            continue

        historico.registar_transicao(
            db, controlo_empresa=ce, estado_novo=EstadoControlo.EM_PROGRESSO,
            empresa=empresa, origem=OrigemTransicao.SISTEMA,
        )
        ce.estado = EstadoControlo.EM_PROGRESSO
        ce.aprovado_por_id = None
        ce.data_aprovacao = None
        db.add(ce)
        stats["rebaixados"] += 1

        # 5. Administradores da empresa e implementador do controlo.
        destinatarios = {
            u.id for u in db.exec(
                select(Utilizador).where(
                    Utilizador.empresa_id == empresa.id,
                    Utilizador.ativo.is_(True),
                    Utilizador.role.in_([RoleUtilizador.ADMIN, RoleUtilizador.SUBADMIN]),
                )
            ).all()
        }
        if ce.implementador_id:
            destinatarios.add(ce.implementador_id)
        for uid in destinatarios:
            if criar_notificacao(
                db, empresa_id=empresa.id, utilizador_id=uid, codigo=NOTIF_CODIGO,
                params={"controlo": control.code}, entidade_id=ce.id,
                controlo_empresa_id=ce.id, dedup_partes=(ce.id, revision),
            ) is not None:
                stats["notificacoes"] += 1
    db.commit()

    invalidar_cache_framework()
    stats["aplicado"] = True
    return stats


def upgrade() -> None:
    if "official_description" not in _colunas("control_locales"):
        op.add_column("control_locales", sa.Column("official_description", sa.Text(), nullable=True))
    if "criteria" not in _colunas("maturity_level_locales"):
        op.add_column("maturity_level_locales", sa.Column("criteria", sa.Text(), nullable=True))

    from sqlmodel import Session

    with Session(op.get_bind()) as db:
        apply_upgrade(db)


def downgrade() -> None:
    # Os dados (textos e checklists) não se revertem: o conteúdo antigo deixou de ser
    # válido. O rollback faz-se por restauro da base de dados. Só se tiram as colunas.
    if "criteria" in _colunas("maturity_level_locales"):
        op.drop_column("maturity_level_locales", "criteria")
    if "official_description" in _colunas("control_locales"):
        op.drop_column("control_locales", "official_description")
