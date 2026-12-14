"""url_parser: parse_agent_target para ID, nombre y URL de GachaBase."""

from __future__ import annotations

from dataclasses import dataclass


class AgentTargetError(TypeError, ValueError):
    """Error de validación de parse_agent_target.

    Hereda de TypeError y ValueError a la vez para que tanto
    ``except TypeError`` como ``except ValueError`` lo capturen.
    """


@dataclass(frozen=True)
class AgentTarget:
    """Objetivo de agente parseado.

    Attributes:
        id: ID numérico de agente (string) cuando se parseó un ID o URL de
            GachaBase.
        name: Nombre del agente cuando se parseó un nombre.
    """

    id: str | None = None
    name: str | None = None

    def __repr__(self) -> str:
        if self.id is not None:
            return f"AgentTarget(id={self.id!r})"
        return f"AgentTarget(name={self.name!r})"


_GACHABASE_AGENTS = "https://zzz.gachabase.net/agents/"


def parse_agent_target(raw: str) -> AgentTarget:
    """Parsea un objetivo de agente crudo.

    Acepta:
    - ID numérico: ``"1671"``
    - Nombre: ``"Anby"``
    - URL de GachaBase:
      ``https://zzz.gachabase.net/agents/1671/1671/beta?lang=en``

    Devuelve:
        AgentTarget con ``.id`` (ID o URL) o ``.name`` (nombre).

    Raises:
        AgentTargetError: si ``raw`` no es str, es None, vacío o solo
            espacios en blanco. Hereda de TypeError y ValueError.
    """
    if not isinstance(raw, str):
        raise AgentTargetError(
            f"raw must be a str, got {type(raw).__name__}: {raw!r}"
        )

    target = raw.strip()

    if not target:
        raise AgentTargetError("raw must be a non-empty string")

    # URL de GachaBase: extraer el ID de la ruta /agents/{id}/...
    if target.startswith(_GACHABASE_AGENTS):
        segment = target[len(_GACHABASE_AGENTS):].split("/")[0]
        if segment.isdigit():
            return AgentTarget(id=segment)
        raise AgentTargetError(
            f"no se pudo extraer el ID de agente de la URL: {raw!r}"
        )

    # ID numérico (los ceros a la izquierda se preservan como string)
    if target.isdigit():
        return AgentTarget(id=target)

    # Nombre de agente (se preservan mayúsculas/minúsculas y unicode)
    return AgentTarget(name=target)
