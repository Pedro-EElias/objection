from dataclasses import dataclass
from typing import Optional

from objection.config import CONFIG_PADRAO
from objection.dominio.enums import FasePartida, ResultadoVeredito, StatusConta
from objection.dominio.regras import calcular_pontuacao
from objection.dominio.usuario import Jogador
from objection.excecoes import DadosInvalidosException


@dataclass(frozen=True)
class EntradaRanking:
    posicao: int
    id_jogador: str
    apelido: str
    pontuacao: int
    venceu: bool
    confianca: int
    suspeita: int
    rodadas: int
    id_juiz: Optional[str]
    id_partida: str


@dataclass(frozen=True)
class EstatisticasJogador:
    partidas: int
    vitorias: int
    derrotas: int
    taxa_vitoria: int
    melhor_pontuacao: int
    media_pontuacao: int


class ServicoRanking:
    """Ranking por caso: a melhor partida concluída de cada jogador ativo.

    Critérios, nesta ordem: pontuação, confiança final (maior), suspeita final (menor)
    e rodadas usadas (menos). Nada é gravado: tudo é calculado a partir das partidas salvas.
    """

    def __init__(self, repos, config=CONFIG_PADRAO):
        self._repos = repos
        self._config = config

    def pontuacao(self, partida) -> int:
        v = partida.veredito
        if v is None:
            raise DadosInvalidosException("A partida ainda não tem veredito.")
        return calcular_pontuacao(v.resultado is ResultadoVeredito.FAVORAVEL,
                                  v.confianca_final, v.suspeita_final, self._config)

    def ranking_do_caso(self, id_caso, limite: Optional[int] = 10) -> list:
        if limite is not None and (isinstance(limite, bool) or not isinstance(limite, int) or limite < 1):
            raise DadosInvalidosException("O limite do ranking deve ser um inteiro positivo.")
        melhores = {}
        for jogador, partida in self._concluidas(id_caso):
            atual = melhores.get(jogador.id)
            if atual is None or self._chave(partida) < self._chave(atual[1]):
                melhores[jogador.id] = (jogador, partida)
        ordenados = sorted(melhores.values(),
                           key=lambda par: (self._chave(par[1]), par[0].apelido.lower(), par[1].id))
        entradas, anterior = [], None
        for indice, (jogador, partida) in enumerate(ordenados, start=1):
            chave = self._chave(partida)
            posicao = entradas[-1].posicao if chave == anterior else indice
            anterior = chave
            v = partida.veredito
            entradas.append(EntradaRanking(
                posicao, jogador.id, jogador.apelido, self.pontuacao(partida),
                v.resultado is ResultadoVeredito.FAVORAVEL, v.confianca_final, v.suspeita_final,
                partida.rodada, partida.id_juiz, partida.id))
        return entradas if limite is None else entradas[:limite]

    def posicao(self, usuario, id_caso) -> Optional[int]:
        """Posição do jogador no ranking do caso, ou None se ainda não concluiu uma partida."""
        for entrada in self.ranking_do_caso(id_caso, limite=None):
            if entrada.id_jogador == usuario.id:
                return entrada.posicao
        return None

    def estatisticas(self, usuario) -> EstatisticasJogador:
        pontos, vitorias = [], 0
        for jogador, partida in self._concluidas():
            if jogador.id != usuario.id:
                continue
            pontos.append(self.pontuacao(partida))
            vitorias += partida.veredito.resultado is ResultadoVeredito.FAVORAVEL
        total = len(pontos)
        if total == 0:
            return EstatisticasJogador(0, 0, 0, 0, 0, 0)
        return EstatisticasJogador(total, vitorias, total - vitorias, round(100 * vitorias / total),
                                   max(pontos), round(sum(pontos) / total))

    def _chave(self, partida):
        v = partida.veredito
        return (-self.pontuacao(partida), -v.confianca_final, v.suspeita_final, partida.rodada)

    def _concluidas(self, id_caso=None):
        usuarios = {u.id: u for u in self._repos.usuarios.listar()}
        for partida in self._repos.partidas.listar():
            if partida.fase is not FasePartida.ENCERRADA or partida.veredito is None:
                continue
            if id_caso is not None and partida.id_caso != id_caso:
                continue
            jogador = usuarios.get(partida.id_jogador)
            if isinstance(jogador, Jogador) and jogador.status is StatusConta.ATIVA:
                yield jogador, partida
