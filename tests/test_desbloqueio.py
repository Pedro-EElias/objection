"""RN13: um caso só é liberado depois de vencer o anterior."""
import pytest

from objection.app.controlador import ControladorPartida, SessaoApp
from objection.dominio.enums import FasePartida
from objection.excecoes import CasoBloqueadoException, DadosInvalidosException
from tests.apoio_casos import encerrar_partida


@pytest.fixture
def sessao(tmp_path, relogio):
    return SessaoApp(tmp_path, relogio=relogio, semente=3)


@pytest.fixture
def ana(sessao):
    return sessao.auth.cadastrar_jogador("ana", "Senha@123")


def test_o_primeiro_caso_esta_sempre_liberado(sessao, ana):
    estado = sessao.desbloqueio.estado(ana, "caso-1")
    assert estado.liberado and estado.id_anterior is None
    assert ControladorPartida.nova(sessao, ana, "caso-1", "formalista").fase is FasePartida.PREPARACAO


@pytest.mark.parametrize("id_caso,anterior", [("caso-2", "A Relíquia Desaparecida"),
                                              ("caso-3", "O Contrato Fantasma")])
def test_caso_posterior_nasce_bloqueado_e_nao_inicia_partida(sessao, ana, id_caso, anterior):
    estado = sessao.desbloqueio.estado(ana, id_caso)
    assert not estado.liberado and estado.titulo_anterior == anterior
    with pytest.raises(CasoBloqueadoException) as erro:
        ControladorPartida.nova(sessao, ana, id_caso, "formalista")
    assert anterior in str(erro.value)
    assert sessao.partidas_do_jogador(ana) == []


def test_vencer_o_caso_anterior_libera_o_proximo(sessao, ana):
    encerrar_partida(sessao, ana, "caso-1", venceu=True)
    assert sessao.desbloqueio.liberado(ana, "caso-2")
    assert ControladorPartida.nova(sessao, ana, "caso-2", "cinico").partida.id_caso == "caso-2"


def test_a_liberacao_nao_pula_casos(sessao, ana):
    encerrar_partida(sessao, ana, "caso-1", venceu=True)
    assert not sessao.desbloqueio.liberado(ana, "caso-3")
    with pytest.raises(CasoBloqueadoException):
        ControladorPartida.nova(sessao, ana, "caso-3", "formalista")


def test_cadeia_completa_libera_o_caso_3(sessao, ana):
    encerrar_partida(sessao, ana, "caso-1", venceu=True)
    encerrar_partida(sessao, ana, "caso-2", venceu=True)
    assert sessao.desbloqueio.liberado(ana, "caso-3")


def test_derrota_nao_libera(sessao, ana):
    encerrar_partida(sessao, ana, "caso-1", venceu=False)
    assert not sessao.desbloqueio.liberado(ana, "caso-2")


def test_partida_em_andamento_nao_libera(sessao, ana):
    ControladorPartida.nova(sessao, ana, "caso-1", "formalista")
    assert not sessao.desbloqueio.liberado(ana, "caso-2")


def test_basta_uma_vitoria_mesmo_depois_de_derrotas(sessao, ana):
    encerrar_partida(sessao, ana, "caso-1", venceu=False)
    encerrar_partida(sessao, ana, "caso-1", venceu=True)
    assert sessao.desbloqueio.liberado(ana, "caso-2")


def test_vitoria_de_outro_jogador_nao_conta(sessao, ana):
    bia = sessao.auth.cadastrar_jogador("bia", "Senha@123")
    encerrar_partida(sessao, bia, "caso-1", venceu=True)
    assert sessao.desbloqueio.liberado(bia, "caso-2")
    assert not sessao.desbloqueio.liberado(ana, "caso-2")


def test_a_liberacao_e_derivada_das_partidas_salvas(sessao, ana):
    partida = encerrar_partida(sessao, ana, "caso-1", venceu=True)
    sessao.partidas.excluir(ana, partida.id)
    assert not sessao.desbloqueio.liberado(ana, "caso-2")


def test_administrador_nao_sofre_bloqueio(sessao, admin):
    assert all(sessao.desbloqueio.liberado(admin, i) for i in ("caso-1", "caso-2", "caso-3"))


def test_caso_desconhecido(sessao, ana):
    with pytest.raises(DadosInvalidosException):
        sessao.desbloqueio.estado(ana, "caso-99")
