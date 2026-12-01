"""Testes de cada caso do catálogo: integridade, vencibilidade, armadilhas e dificuldade crescente."""
import pytest

from tests.apoio_casos import existe_vitoria_com_sorte, jogar_argumentos, taxa_de_vitoria
from objection.casos.catalogo import listar_casos
from objection.config import CONFIG_PADRAO
from objection.dominio.acao import (
    Argumento, Blefe, Investigacao, PrepararAlibi, PrepararTestemunha, TentativaSuborno,
)
from objection.dominio.juiz import todos_os_juizes

# Preparação de referência de cada caso: a que um jogador bem informado faria.
ROTEIROS = {
    "caso-1": ("i-catraca", "i-pericia", "i-corredor", "t-corredor"),
    "caso-2": ("i-log", "i-junta", "i-extrato", "i-emails", "i-rastreio"),
    "caso-3": ("i-laudo", "i-eletricista", "i-hospital", "i-fiacao", "t-eletricista"),
}

CASOS = [pytest.param(e, id=e.id) for e in listar_casos()]


def _usadas(caso, opcoes) -> set:
    usadas = set()
    for e in caso.evidencias:
        usadas |= set(e.sustenta) | set(e.refuta)
    for par in caso._pares:
        usadas |= set(par)
    for o in opcoes:
        usadas |= set(getattr(o, "afirmacoes", ()))
        if isinstance(o, PrepararAlibi):
            usadas.add(o.afirmacao_alibi)
    return usadas


# ---------------------------------------------------------------- integridade
@pytest.mark.parametrize("entrada", CASOS)
def test_integridade_do_caso(entrada):
    caso, opcoes = entrada.criar_caso(), entrada.criar_opcoes()
    assert caso.id == entrada.id and entrada.sinopse
    ids = [o.id for o in opcoes]
    assert len(ids) == len(set(ids))
    catalogo = caso.catalogo_afirmacoes
    assert 8 <= len(catalogo) <= 12 and all(catalogo.values())
    assert _usadas(caso, opcoes) <= set(catalogo)
    assert 4 <= len(caso.evidencias) <= 6
    assert caso._pares and all(a in catalogo and b in catalogo for a, b in caso._pares)
    investigadas = []
    for o in opcoes:
        if isinstance(o, Investigacao):
            caso.evidencia(o.id_evidencia)
            investigadas.append(o.id_evidencia)
        if isinstance(o, PrepararTestemunha):
            assert caso.tem_testemunha(o.id_testemunha)
        for ev in getattr(o, "evidencias_citadas", ()):
            caso.evidencia(ev)
    assert sorted(investigadas) == sorted(e.id for e in caso.evidencias)


@pytest.mark.parametrize("entrada", CASOS)
def test_opcoes_completas(entrada):
    opcoes = entrada.criar_opcoes()
    por_tipo = lambda t: [o for o in opcoes if isinstance(o, t)]  # noqa: E731
    assert por_tipo(PrepararTestemunha) and por_tipo(PrepararAlibi) and por_tipo(TentativaSuborno)
    assert len(por_tipo(Argumento)) >= 5
    assert sorted(b.nivel for b in por_tipo(Blefe)) == [1, 2, 3]


# ------------------------------------------------------ dificuldade declarada
def test_dificuldade_cresce_com_a_ordem_do_catalogo():
    casos = [e.criar_caso() for e in listar_casos()]
    assert [c.dificuldade for c in casos] == list(range(1, len(casos) + 1))
    for antes, depois in zip(casos, casos[1:]):
        assert depois.confianca_minima_vitoria >= antes.confianca_minima_vitoria
        assert depois.suspeita_maxima_vitoria <= antes.suspeita_maxima_vitoria
        assert (depois.confianca_minima_vitoria, -depois.suspeita_maxima_vitoria) > \
               (antes.confianca_minima_vitoria, -antes.suspeita_maxima_vitoria)


def test_taxa_de_vitoria_do_roteiro_de_referencia_cai_a_cada_caso():
    medias = []
    for entrada in listar_casos():
        taxas = [taxa_de_vitoria(entrada, juiz, ROTEIROS[entrada.id], partidas=300)
                 for juiz in todos_os_juizes()]
        medias.append(sum(taxas) / len(taxas))
    for antes, depois in zip(medias, medias[1:]):
        assert antes - depois >= 0.05, medias


# ------------------------------------------------------------- vencibilidade
@pytest.mark.parametrize("entrada", CASOS)
@pytest.mark.parametrize("juiz", todos_os_juizes(), ids=lambda j: j.id)
def test_o_caso_e_vencivel_so_com_argumentos_dentro_do_orcamento(entrada, juiz):
    assert existe_vitoria_com_sorte(entrada, juiz)


@pytest.mark.parametrize("entrada", CASOS)
def test_o_roteiro_de_referencia_vence_na_pratica_com_cada_juiz(entrada):
    for juiz in todos_os_juizes():
        assert taxa_de_vitoria(entrada, juiz, ROTEIROS[entrada.id], partidas=200) >= 0.35, juiz.id


@pytest.mark.parametrize("entrada", CASOS)
def test_nao_da_para_fazer_tudo_com_o_orcamento(entrada):
    preparo = [o for o in entrada.criar_opcoes()
               if isinstance(o, (Investigacao, PrepararTestemunha, PrepararAlibi))]
    assert sum(o.custo for o in preparo) > CONFIG_PADRAO.orcamento_inicial


@pytest.mark.parametrize("entrada", CASOS)
def test_roteiro_de_referencia_cabe_no_orcamento(entrada):
    custos = {o.id: o.custo for o in entrada.criar_opcoes()}
    assert sum(custos[i] for i in ROTEIROS[entrada.id]) <= CONFIG_PADRAO.orcamento_inicial


# ------------------------------------------------------------------ armadilha
@pytest.mark.parametrize("entrada", CASOS)
def test_ha_uma_prova_que_refuta_um_argumento_tentador(entrada):
    caso = entrada.criar_caso()
    argumentos = [o for o in entrada.criar_opcoes() if isinstance(o, Argumento)]
    armadilhas = [(e.id, a.id) for e in caso.evidencias for a in argumentos
                  if set(e.refuta) & set(a.afirmacoes)]
    assert armadilhas


@pytest.mark.parametrize("entrada", CASOS)
def test_argumento_contradito_por_prova_descoberta_gera_objecao(entrada):
    from objection.dominio.enums import Classificacao
    from objection.game.motor_jogo import MotorJogo
    caso = entrada.criar_caso()
    opcoes = {o.id: o for o in entrada.criar_opcoes()}
    argumento, prova = next((a, e) for e in caso.evidencias for a in opcoes.values()
                            if isinstance(a, Argumento) and set(e.refuta) & set(a.afirmacoes))
    juiz = todos_os_juizes()[0]
    motor = MotorJogo(semente=1)
    partida = motor.iniciar_partida(caso, "p")
    motor.executar_acao(partida, caso, juiz, next(
        o for o in opcoes.values() if isinstance(o, Investigacao) and o.id_evidencia == prova.id))
    motor.iniciar_julgamento(partida)
    resultado = motor.executar_acao(partida, caso, juiz, argumento)
    assert resultado.classificacao is Classificacao.CONTRADITORIO


# ------------------------------------------------ nada vence sem prova
@pytest.mark.parametrize("entrada", CASOS)
def test_argumentos_sem_prova_no_caso_nao_bastam_nem_com_sorte(entrada):
    """Argumentos que nenhuma prova do caso sustenta rendem pouco: juntos não alcançam a meta."""
    caso = entrada.criar_caso()
    sustentadas = {t for e in caso.evidencias for t in e.sustenta}
    sem_prova = [o for o in entrada.criar_opcoes()
                 if isinstance(o, Argumento) and not set(o.afirmacoes) & sustentadas]
    assert sem_prova
    ganho = len(sem_prova) * CONFIG_PADRAO.ganho_argumento
    assert CONFIG_PADRAO.confianca_inicial + ganho < caso.confianca_minima_vitoria


@pytest.mark.parametrize("entrada", CASOS)
@pytest.mark.parametrize("juiz", todos_os_juizes(), ids=lambda j: j.id)
def test_sem_investigar_nada_nao_se_vence(entrada, juiz):
    assert not any(jogar_argumentos(entrada, juiz, (), semente=s) for s in range(200))
