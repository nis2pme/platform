"""
Modelos SQLModel do módulo de empresas (tenants).
Empresa é a raiz do isolamento multi-tenant — todas as outras
entidades têm empresa_id como FK obrigatória.
"""
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING, Any

from sqlalchemy import Column, JSON, Text, and_
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:  # só para as anotações da relação; evita o import circular
    from app.auth.models import Utilizador


class DimensaoEmpresa(str, Enum):
    """
    Dimensão da empresa segundo a definição europeia de PME.
    Determina obrigações de conformidade NIS2.
    """

    MICRO = "micro"          # < 10 trabalhadores, < 2 M€ vol. negócios
    PEQUENA = "pequena"      # < 50 trabalhadores, < 10 M€
    MEDIA = "media"          # < 250 trabalhadores, < 50 M€
    GRANDE = "grande"        # >= 250 trabalhadores ou >= 50 M€


class TipoEntidade(str, Enum):
    """
    Classificação ao abrigo do RJC (transposição da NIS2).
    Classificação legal — depende do setor e dimensão da empresa.
    """

    BASE = "base"              # micro/PME sem obrigações NIS2 explícitas
    IMPORTANTE = "importante"  # Anexo II do RJC
    ESSENCIAL = "essencial"    # Anexo I do RJC — requisitos mais exigentes


class NivelQNRCS(str, Enum):
    """
    Nível de conformidade QNRCS escolhido pela empresa.
    Determina os thresholds mínimos exigidos para cada controlo.
    Separado da classificação NIS2 — a empresa pode escolher um nível
    acima do mínimo legal obrigatório.

    Nota: nomes em minúsculas para coincidir com os valores guardados na BD
    (coluna VARCHAR — SQLAlchemy usa .name como chave de lookup).
    """

    basico = "basico"            # Nível mínimo — corresponde a entidade base
    substancial = "substancial"  # Nível intermédio — corresponde a entidade importante
    elevado = "elevado"          # Nível máximo — corresponde a entidade essencial


class Empresa(SQLModel, table=True):
    """
    Tenant raiz da plataforma. Cada PME cliente tem um registo aqui.
    Toda a query de dados deve filtrar por empresa_id do utilizador autenticado.
    """

    __tablename__ = "empresas"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        primary_key=True,
        index=True,
    )
    nome: str = Field(max_length=500)  # cifrado em repouso — tamanho aumentado para token Fernet
    nif: str | None = Field(default=None, max_length=500)  # cifrado em repouso
    email: str | None = Field(default=None, max_length=500)  # cifrado em repouso
    website: str | None = Field(default=None, max_length=500)  # cifrado em repouso

    # Classificação NIS2
    setor: str | None = Field(default=None, max_length=100)
    dimensao: DimensaoEmpresa | None = Field(default=None)
    tipo_entidade: TipoEntidade = Field(default=TipoEntidade.BASE)

    # Nível QNRCS — escolhido pela empresa; determina os thresholds mínimos.
    # None → derivado automaticamente de tipo_entidade (fallback de retrocompatibilidade).
    nivel_qnrcs: NivelQNRCS | None = Field(default=None)

    # Estado da conta
    ativo: bool = Field(default=True)
    suspenso: bool = Field(default=False)   # suspensão administrativa (mecanismo multi-tenant)
    onboarding_completo: bool = Field(default=False)

    # Framework de conformidade ativo (V2). Quando definido, o tenant usa a camada V2.
    # Herdado automaticamente do framework com is_default=True no momento do registo.
    framework_id: uuid.UUID | None = Field(
        default=None, foreign_key="frameworks.id", nullable=True, index=True
    )

    # Locale preferido — usado em todas as queries de conteúdo textual dos frameworks
    locale_preferido: str = Field(default="pt", max_length=10)

    # Chave Ed25519 com que ESTA empresa assina os dossiês para o auditor —
    # uma por empresa, não por instalação: em SaaS, uma chave partilhada
    # faria todos os clientes apresentarem a mesma identidade ao auditor.
    # Privada cifrada em repouso (como a PII); gerada no primeiro uso.
    dossie_chave_priv: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    dossie_chave_pub: str | None = Field(default=None, max_length=64)
    dossie_chave_criada_em: datetime | None = Field(default=None)

    # Plano comercial pedido no registo (SaaS) e o instante em que o gateway
    # confirmou o provisionamento dos direitos. Vazios em on-prem. `plano`
    # preenchido com `plano_provisionado_em` a None = por reconciliar (tick).
    plano: str | None = Field(default=None, max_length=32)
    plano_provisionado_em: datetime | None = Field(default=None)
    # Fim do período de avaliação (SaaS, plano "trial"). A data é a da borda de
    # registo — é ela que suspende a conta — e é a mesma que segue para o
    # gateway; daqui lê-se o aviso de fim do trial. Vazia nos restantes casos.
    trial_expira_em: datetime | None = Field(default=None)

    # Timestamps — geridos automaticamente
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    deleted_at: datetime | None = Field(default=None)  # soft delete

    # Configurações da empresa — guardadas como JSON
    # config_seguranca: preferências de segurança do tenant (2FA obrigatório, sessão, etc.)
    # config_notificacoes: preferências de notificações por email do tenant
    config_seguranca: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )
    config_notificacoes: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )

    # Relationships (declaradas aqui para referência; evita imports circulares)
    utilizadores: list["Utilizador"] = Relationship(back_populates="empresa")  # type: ignore[name-defined]


def empresa_em_servico():
    """Condição SQL de uma empresa em serviço: ativa, não suspensa e não apagada.

    É a regra dos trabalhos de fundo (ticks e avisos por email). Uma empresa
    suspensa — um trial que terminou, por exemplo — já não consegue entrar, e
    não pode continuar a receber emails nem a acumular avisos que ninguém lê.
    """
    return and_(
        Empresa.ativo.is_(True),  # type: ignore[attr-defined]
        Empresa.suspenso.is_(False),  # type: ignore[attr-defined]
        Empresa.deleted_at.is_(None),  # type: ignore[union-attr]
    )
