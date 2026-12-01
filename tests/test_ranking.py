import pytest

from objection.config import ConfigBalanceamento
from objection.dominio.enums import FasePartida
from objection.dominio.regras import calcular_pontuacao
from objection.excecoes import DadosInvalidosException
from objection.persistencia.fabrica import criar_repositorios
from objection.servicos.ranking import ServicoRanking

CFG = ConfigBalanceamento()


def concluir(repos, motor, caso, jogador, id_partida, confianca, suspeita, rodadas=0, id_juiz="formalista"):
    p = motor.iniciar_partida(caso, id_partida, jogador, id_juiz)
    motor.iniciar_julgamento(p)
    p.ajustar_confianca(confianca - p.confianca)
    p.ajustar_suspeita(suspeita - p.suspeita)
    for _ in range(rodadas):
        p.avancar_rodada()
    motor.emitir_veredito(p, caso)
    repos.partidas.salvar(p)
    return p


@pytest.fixture
def ranking(repos):
    return ServicoRanking(repos)


@pytest.fixture
def bia(auth):
    return auth.cadastrar_jogador("bia", "Senha@123")


@pytest.fixture
def caio(auth):
    return auth.cadastrar_jogador("caio", "Senha@123")


# ------------------------------------------------------------ pontuação
def test_pontuacao_de_vitoria_soma_a_base_e_pondera_confianca_e_suspeita():
    assert calcular_pontuacao(True, 80, 20, CFG) == 1000 + 400 - 60


def test_pontuacao_de_derrota_nao_tem_base():
    assert calcular_pontuacao(False, 40, 10, CFG) == 200 - 30


def test_pontuacao_nunca_fica_negativa():
    assert calcular_pontuacao(False, 0, 70, CFG) == 0


def test_toda_vitoria_vale_mais_que_qualquer_derrota(caso):
    vitorias, derrotas = [], []
    for conf in range(101):
        for susp in range(101):
            venceu = conf >= caso.confianca_minima_vitoria and susp < caso.suspeita_maxima_vitoria
            (vitorias if venceu else derrotas).append(calcular_pontuacao(venceu, conf, susp, CFG))
    assert min(vitorias) > max(derrotas)


def test_pontuacao_da_partida_exige_veredito(ranking, motor, caso, jogador):
    p = motor.iniciar_partida(caso, "P1", jogador)
    with pytest.raises(DadosInvalidosException):
        ranking.pontuacao(p)


def test_pesos_vem_da_configuracao(repos, motor, caso, jogador):
    p = concluir(repos, motor, caso, jogador, "P1", 80, 20)
    assert ServicoRanking(repos, ConfigBalanceamento(pontos_vitoria=0)).pontuacao(p) == 400 - 60


# -------------------------------------------------------------- ordenação
def test_ordena_por_pontuacao(repos, ranking, motor, caso, jogador, bia, caio):
    concluir(repos, motor, caso, jogador, "A", 70, 30)
    concluir(repos, motor, caso, bia, "B", 90, 10)
    concluir(repos, motor, caso, caio, "C", 40, 20)
    r = ranking.ranking_do_caso(caso.id)
    assert [e.apelido for e in r] == ["bia", "ana", "caio"]
    assert [e.posicao for e in r] == [1, 2, 3]
    assert [e.venceu for e in r] == [True, True, False]


def test_cada_jogador_aparece_uma_vez_com_a_melhor_partida(repos, ranking, motor, caso, jogador):
    concluir(repos, motor, caso, jogador, "A", 60, 40)
    melhor = concluir(repos, motor, caso, jogador, "B", 95, 5)
    concluir(repos, motor, caso, jogador, "C", 10, 60)
    r = ranking.ranking_do_caso(caso.id)
    assert len(r) == 1 and r[0].id_partida == melhor.id


def test_desempate_prefere_maior_confianca(repos, ranking, motor, caso, jogador, bia):
    concluir(repos, motor, caso, jogador, "A", 60, 0)   # 1000 + 300
    concluir(repos, motor, caso, bia, "B", 63, 5)       # 1000 + 315 - 15
    r = ranking.ranking_do_caso(caso.id)
    assert r[0].pontuacao == r[1].pontuacao
    assert [e.apelido for e in r] == ["bia", "ana"]
    assert [e.posicao for e in r] == [1, 2]


def test_desempate_final_prefere_menos_rodadas(repos, ranking, motor, caso, jogador, bia):
    concluir(repos, motor, caso, jogador, "A", 80, 10, rodadas=4)
    concluir(repos, motor, caso, bia, "B", 80, 10, rodadas=2)
    assert [e.apelido for e in ranking.ranking_do_caso(caso.id)] == ["bia", "ana"]


def test_empate_total_divide_a_posicao(repos, ranking, motor, caso, jogador, bia, caio):
    concluir(repos, motor, caso, jogador, "A", 80, 10)
    concluir(repos, motor, caso, bia, "B", 80, 10)
    concluir(repos, motor, caso, caio, "C", 50, 10)
    assert [e.posicao for e in ranking.ranking_do_caso(caso.id)] == [1, 1, 3]


# ------------------------------------------------------------ quem entra
def test_ignora_partidas_nao_concluidas_e_de_outros_casos(repos, ranking, motor, caso, jogador, bia, caio):
    concluir(repos, motor, caso, jogador, "A", 80, 10)
    abandonada = motor.iniciar_partida(caso, "B", bia)
    motor.abandonar(abandonada)
    repos.partidas.salvar(abandonada)
    em_andamento = motor.iniciar_partida(caso, "C", caio)
    motor.iniciar_julgamento(em_andamento)
    repos.partidas.salvar(em_andamento)
    assert [e.apelido for e in ranking.ranking_do_caso(caso.id)] == ["ana"]
    assert ranking.ranking_do_caso("outro-caso") == []


def test_conta_suspensa_sai_do_ranking_e_volta_ao_reativar(repos, ranking, motor, caso, jogador, bia):
    concluir(repos, motor, caso, jogador, "A", 80, 10)
    concluir(repos, motor, caso, bia, "B", 70, 10)
    bia.suspender()
    repos.usuarios.salvar(bia)
    assert [e.apelido for e in ranking.ranking_do_caso(caso.id)] == ["ana"]
    bia.reativar()
    repos.usuarios.salvar(bia)
    assert len(ranking.ranking_do_caso(caso.id)) == 2


def test_partida_de_conta_removida_nao_aparece(repos, ranking, motor, caso, jogador):
    concluir(repos, motor, caso, jogador, "A", 80, 10)
    repos.usuarios.remover(jogador.id)
    assert ranking.ranking_do_caso(caso.id) == []


def test_limite_do_ranking(repos, ranking, motor, caso, auth):
    for i in range(12):
        concluir(repos, motor, caso, auth.cadastrar_jogador(f"jog{i:02d}", "Senha@123"), f"P{i}", 50 + i, 10)
    assert len(ranking.ranking_do_caso(caso.id)) == 10
    assert len(ranking.ranking_do_caso(caso.id, limite=3)) == 3
    assert len(ranking.ranking_do_caso(caso.id, limite=None)) == 12


@pytest.mark.parametrize("limite", [0, -1, "5", 2.5, True])
def test_limite_invalido(ranking, caso, limite):
    with pytest.raises(DadosInvalidosException):
        ranking.ranking_do_caso(caso.id, limite=limite)


# --------------------------------------------------------------- posição
def test_posicao_do_jogador(repos, ranking, motor, caso, jogador, bia, caio):
    concluir(repos, motor, caso, jogador, "A", 70, 30)
    concluir(repos, motor, caso, bia, "B", 90, 10)
    assert ranking.posicao(bia, caso.id) == 1
    assert ranking.posicao(jogador, caso.id) == 2
    assert ranking.posicao(caio, caso.id) is None


def test_posicao_conta_alem_do_limite_exibido(repos, ranking, motor, caso, auth):
    jogadores = [auth.cadastrar_jogador(f"jog{i:02d}", "Senha@123") for i in range(12)]
    for i, j in enumerate(jogadores):
        concluir(repos, motor, caso, j, f"P{i}", 40 + i * 5, 10)
    assert len(ranking.ranking_do_caso(caso.id)) == 10
    assert ranking.posicao(jogadores[0], caso.id) == 12


# ---------------------------------------------------------- estatísticas
def test_estatisticas_sem_partidas(ranking, jogador):
    s = ranking.estatisticas(jogador)
    assert (s.partidas, s.vitorias, s.derrotas, s.taxa_vitoria, s.melhor_pontuacao, s.media_pontuacao) == (0,) * 6


def test_estatisticas_somam_todas_as_partidas_concluidas(repos, ranking, motor, caso, jogador):
    concluir(repos, motor, caso, jogador, "A", 80, 20)   # 1340
    concluir(repos, motor, caso, jogador, "B", 40, 10)   # 170
    concluir(repos, motor, caso, jogador, "C", 90, 10)   # 1420
    abandonada = motor.iniciar_partida(caso, "D", jogador)
    motor.abandonar(abandonada)
    repos.partidas.salvar(abandonada)
    s = ranking.estatisticas(jogador)
    assert (s.partidas, s.vitorias, s.derrotas, s.taxa_vitoria) == (3, 2, 1, 67)
    assert (s.melhor_pontuacao, s.media_pontuacao) == (1420, round((1340 + 170 + 1420) / 3))


# ------------------------------------------------------------ persistência
def test_ranking_sobrevive_a_reabrir_os_arquivos(tmp_path, repos, motor, caso, jogador, bia):
    concluir(repos, motor, caso, jogador, "A", 70, 30)
    concluir(repos, motor, caso, bia, "B", 90, 10)
    antes = ServicoRanking(repos).ranking_do_caso(caso.id)
    depois = ServicoRanking(criar_repositorios(tmp_path)).ranking_do_caso(caso.id)
    assert antes == depois and depois[0].apelido == "bia"
    assert all(p.fase is FasePartida.ENCERRADA for p in criar_repositorios(tmp_path).partidas.listar())
