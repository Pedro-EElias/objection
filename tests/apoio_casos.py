"""Auxiliares de simulação dos casos: partidas completas jogadas só com o motor."""
import itertools

from objection.casos.catalogo import obter_caso
from objection.config import CONFIG_PADRAO
from objection.dominio.acao import Argumento, Investigacao, PrepararAlibi, PrepararTestemunha
from objection.dominio.enums import FasePartida, ResultadoVeredito
from objection.game.motor_jogo import MotorJogo


class SorteSempreFavoravel:
    """Faz todo teste de probabilidade dar certo, para provar que existe uma sequência vencedora."""

    @staticmethod
    def randint(a, b):
        return a


def _iniciar(entrada, juiz, preparo, motor):
    caso = entrada.criar_caso()
    opcoes = {o.id: o for o in entrada.criar_opcoes()}
    partida = motor.iniciar_partida(caso, "simulada")
    for id_acao in preparo:
        motor.executar_acao(partida, caso, juiz, opcoes[id_acao])
    motor.iniciar_julgamento(partida)
    return caso, opcoes, partida


def _venceu(motor, partida, caso) -> bool:
    return motor.emitir_veredito(partida, caso).resultado is ResultadoVeredito.FAVORAVEL


def jogar_argumentos(entrada, juiz, preparo, semente=None, sorte=None) -> bool:
    """Prepara, e no julgamento usa só argumentos prontos (o que um Novato pode fazer).

    A escolha é a de um jogador atento: ignora argumentos contraditos pelas provas descobertas
    ou que citam prova não descoberta, prefere os mais sustentados e para ao atingir a meta.
    """
    motor = MotorJogo(semente=semente)
    if sorte is not None:
        motor._rng = sorte
    caso, opcoes, partida = _iniciar(entrada, juiz, preparo, motor)
    descobertas = partida.evidencias_descobertas
    candidatos = []
    for o in opcoes.values():
        if not isinstance(o, Argumento):
            continue
        if caso.evidencias_que_refutam(o.afirmacoes, descobertas):
            continue
        if any(e not in descobertas for e in o.evidencias_citadas):
            continue
        candidatos.append((-len(caso.evidencias_que_sustentam(o.afirmacoes, descobertas)), o.id))
    for _, id_acao in sorted(candidatos):
        if partida.fase is not FasePartida.JULGAMENTO:
            break
        if partida.confianca >= caso.confianca_minima_vitoria:
            break
        motor.executar_acao(partida, caso, juiz, opcoes[id_acao])
    return _venceu(motor, partida, caso)


def taxa_de_vitoria(entrada, juiz, preparo, partidas=300) -> float:
    return sum(jogar_argumentos(entrada, juiz, preparo, semente=s) for s in range(partidas)) / partidas


def acoes_de_preparo(entrada) -> list:
    return [o for o in entrada.criar_opcoes()
            if isinstance(o, (Investigacao, PrepararTestemunha, PrepararAlibi))]


def existe_vitoria_com_sorte(entrada, juiz) -> bool:
    """Busca exaustiva: algum conjunto de investigações dentro do orçamento e algum conjunto de
    argumentos (até o limite de rodadas) vence, supondo que toda alegação convença."""
    opcoes = entrada.criar_opcoes()
    investigacoes = [o for o in opcoes if isinstance(o, Investigacao)]
    argumentos = [o for o in opcoes if isinstance(o, Argumento)]
    orcamento = CONFIG_PADRAO.orcamento_inicial
    for r in range(len(investigacoes) + 1):
        for escolha in itertools.combinations(investigacoes, r):
            if sum(i.custo for i in escolha) > orcamento:
                continue
            for k in range(1, CONFIG_PADRAO.max_rodadas + 1):
                for jogada in itertools.combinations(argumentos, k):
                    motor = MotorJogo()
                    motor._rng = SorteSempreFavoravel()
                    caso = entrada.criar_caso()
                    partida = motor.iniciar_partida(caso, "busca")
                    for i in escolha:
                        motor.executar_acao(partida, caso, juiz, i)
                    motor.iniciar_julgamento(partida)
                    for a in jogada:
                        motor.executar_acao(partida, caso, juiz, a)
                    if _venceu(motor, partida, caso):
                        return True
    return False


def encerrar_partida(sessao, usuario, id_caso, venceu, id_partida=None):
    """Cria e salva uma partida encerrada, favorável ou não, sem depender de sorte."""
    caso = obter_caso(id_caso).criar_caso()
    partida = sessao.motor.iniciar_partida(caso, id_partida or f"{usuario.apelido}-{id_caso}-{venceu}",
                                           usuario, id_juiz="formalista")
    if venceu:
        partida.ajustar_confianca(caso.confianca_minima_vitoria)
    sessao.motor.iniciar_julgamento(partida)
    veredito = sessao.motor.emitir_veredito(partida, caso)
    assert (veredito.resultado.value == "favoravel") is venceu
    sessao.repos.partidas.salvar(partida)
    return partida
