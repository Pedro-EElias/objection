from dataclasses import dataclass
from typing import Optional

from objection.casos.catalogo import listar_casos
from objection.dominio.enums import FasePartida, Permissao, ResultadoVeredito
from objection.excecoes import CasoBloqueadoException, DadosInvalidosException


@dataclass(frozen=True)
class EstadoCaso:
    id: str
    liberado: bool
    id_anterior: Optional[str] = None
    titulo_anterior: Optional[str] = None


class ServicoDesbloqueio:
    """RN13: o caso N é liberado quando o jogador tem uma partida encerrada com veredito favorável no caso N-1.

    Nada é gravado: o estado é derivado das partidas salvas. O primeiro caso do catálogo está sempre
    liberado, e perfis que não jogam (administrador) não sofrem bloqueio.
    """

    def __init__(self, repos, casos=listar_casos):
        self._repos = repos
        self._casos = casos

    def _ordem(self) -> list:
        return list(self._casos())

    def estado(self, usuario, id_caso) -> EstadoCaso:
        ordem = self._ordem()
        ids = [c.id for c in ordem]
        if id_caso not in ids:
            raise DadosInvalidosException(f"Caso desconhecido: {id_caso}")
        indice = ids.index(id_caso)
        if indice == 0:
            return EstadoCaso(id_caso, True)
        anterior = ordem[indice - 1]
        liberado = not usuario.pode(Permissao.JOGAR) or self._venceu(usuario, anterior.id)
        return EstadoCaso(id_caso, liberado, anterior.id, anterior.titulo)

    def liberado(self, usuario, id_caso) -> bool:
        return self.estado(usuario, id_caso).liberado

    def exigir_liberado(self, usuario, id_caso):
        estado = self.estado(usuario, id_caso)
        if not estado.liberado:
            titulo = next(c.titulo for c in self._ordem() if c.id == id_caso)
            raise CasoBloqueadoException(titulo, estado.titulo_anterior)

    def _venceu(self, usuario, id_caso) -> bool:
        return any(
            p.id_jogador == usuario.id and p.id_caso == id_caso and p.fase is FasePartida.ENCERRADA
            and p.veredito is not None and p.veredito.resultado is ResultadoVeredito.FAVORAVEL
            for p in self._repos.partidas.listar())
