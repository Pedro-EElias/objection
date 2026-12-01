"""Tela do ranking: melhores partidas por caso e estatísticas do jogador."""
import flet as ft

from objection.casos.catalogo import listar_casos
from objection.dominio.juiz import criar_juiz
from objection.ui import tema
from objection.ui.componentes import folha
from objection.ui.tema import botao, texto, titulo


def tela_ranking(app, id_caso=None) -> ft.Control:
    casos = listar_casos()
    id_caso = id_caso or casos[0].id
    ranking = app.sessao.ranking
    entradas = ranking.ranking_do_caso(id_caso)
    minha_posicao = ranking.posicao(app.usuario, id_caso)
    seletor = ft.Row([
        botao(c.titulo, lambda e, i=c.id: app.mostrar_ranking(i),
              "principal" if c.id == id_caso else "secundario") for c in casos
    ], spacing=10, wrap=True) if len(casos) > 1 else ft.Container()
    return ft.Container(content=ft.Column([
        app._barra_topo([botao("Voltar", lambda e: app.mostrar_home(), "secundario")]),
        ft.Container(height=10),
        titulo("Ranking", 34),
        seletor,
        ft.ResponsiveRow([
            ft.Column([titulo("Melhores partidas", 26), *_linhas(app, entradas)],
                      col={"xs": 12, "md": 8}, spacing=10),
            ft.Column([titulo("Suas estatísticas", 26), *_estatisticas(app, minha_posicao)],
                      col={"xs": 12, "md": 4}, spacing=10),
        ], spacing=30, run_spacing=30),
    ], spacing=12, scroll=ft.ScrollMode.AUTO), padding=36, expand=True)


def _linhas(app, entradas) -> list:
    if not entradas:
        return [texto("Ninguém concluiu este caso ainda. Seja o primeiro a ouvir o veredito.", 17,
                      tema.CREME_APAGADO, "CorpoItalico")]
    linhas = []
    for e in entradas:
        voce = e.id_jogador == app.usuario.id
        juiz = criar_juiz(e.id_juiz).nome if e.id_juiz else "juiz não registrado"
        resultado = "absolvido" if e.venceu else "condenado"
        rodadas = f"{e.rodadas} rodada" + ("" if e.rodadas == 1 else "s")
        linhas.append(folha(ft.Row([
            ft.Container(texto(f"{e.posicao}º", 26, tema.TINTA, "Fell"), width=56),
            ft.Column([
                texto(e.apelido + (" (você)" if voce else ""), 19, tema.TINTA, "CorpoMedio"),
                texto(f"{resultado}. {juiz}. Confiança {e.confianca}, suspeita {e.suspeita}, "
                      f"{rodadas}.", 14, tema.TINTA, "CorpoItalico"),
            ], spacing=0, expand=True),
            texto(f"{e.pontuacao} pts", 22, tema.TINTA, "CorpoNegrito"),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            faixa_cor=tema.LATAO if voce else tema.PAPEL_ESCURO, padding=12))
    return linhas


def _estatisticas(app, minha_posicao) -> list:
    s = app.sessao.ranking.estatisticas(app.usuario)
    if not s.partidas:
        return [texto("Conclua uma partida para aparecer no ranking.", 17, tema.CREME_APAGADO, "CorpoItalico")]
    posicao = f"{minha_posicao}º lugar neste caso." if minha_posicao else "Sem partida concluída neste caso."
    return [folha(ft.Column([
        texto(posicao, 19, tema.TINTA, "CorpoMedio"),
        texto(f"Partidas concluídas: {s.partidas}", 17, tema.TINTA),
        texto(f"Vitórias: {s.vitorias}. Derrotas: {s.derrotas}.", 17, tema.TINTA),
        texto(f"Taxa de vitória: {s.taxa_vitoria}%", 17, tema.TINTA),
        texto(f"Melhor pontuação: {s.melhor_pontuacao}", 17, tema.TINTA),
        texto(f"Pontuação média: {s.media_pontuacao}", 17, tema.TINTA),
    ], spacing=4), faixa_cor=tema.LATAO, padding=16)]
