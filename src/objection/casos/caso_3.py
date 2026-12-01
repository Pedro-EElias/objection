"""Caso 3: A Noite do Incêndio. Ficha canônica e opções do jogador."""
from objection.dominio.acao import (
    Argumento, Blefe, Investigacao, PrepararAlibi, PrepararTestemunha, TentativaSuborno,
)
from objection.dominio.caso import Caso
from objection.dominio.evidencia import Evidencia

ID = "caso-3"
SINOPSE = (
    "Davi Lacerda, gerente do Galpão Nogueira, é acusado de provocar o incêndio que destruiu o prédio "
    "para receber o seguro. A apólice foi ampliada dois meses antes e o fogo começou de madrugada."
)


def criar_caso() -> Caso:
    return Caso(
        id_caso=ID,
        titulo="A Noite do Incêndio",
        acusacao="Incêndio criminoso e fraude ao seguro do Galpão Nogueira.",
        dificuldade=3,
        confianca_minima_vitoria=87,
        suspeita_maxima_vitoria=35,
        fatos_canonicos=(
            "O fogo começou por volta das 2h10 de 12 de agosto, com o galpão vazio.",
            "O Galpão Nogueira estava segurado em R$ 900 mil.",
            "A apólice foi ampliada dois meses antes do incêndio.",
            "Davi Lacerda gerencia o galpão e tem as chaves do prédio.",
        ),
        evidencias=[
            Evidencia("E1", "Laudo dos bombeiros: o fogo nasceu no quadro elétrico e não há vestígio "
                            "de acelerante.",
                      90, "Corpo de Bombeiros",
                      sustenta=("foco_no_quadro_eletrico", "sem_acelerante"),
                      refuta=("incendio_provocado_por_terceiro",)),
            Evidencia("E2", "Aviso por escrito do eletricista ao proprietário, meses antes: o quadro "
                            "esquentava além do normal e precisava ser trocado.",
                      75, "Documento",
                      sustenta=("proprietario_sabia_do_risco",),
                      refuta=("manutencao_em_dia",)),
            Evidencia("E3", "Livro de visitas do hospital: Davi acompanhava a mãe internada desde as 23h "
                            "e assinou a saída à 1h25.",
                      70, "Hospital", sustenta=("acusado_no_hospital",)),
            Evidencia("E4", "Apólice do seguro: a cobertura subiu 60% e foi assinada por Davi como gerente.",
                      85, "Seguradora", refuta=("sem_motivo_financeiro",)),
            Evidencia("E5", "Câmera do posto de gasolina: o carro de Davi passou na rua do galpão às 1h50.",
                      80, "Vídeo", sustenta=("acusado_perto_do_galpao",),
                      refuta=("acusado_no_hospital",)),
            Evidencia("E6", "Perícia da fiação: o cabeamento de alumínio fora da norma foi instalado "
                            "a mando do proprietário.",
                      85, "Perícia técnica",
                      sustenta=("fiacao_irregular_do_proprietario",)),
        ],
        testemunhas=("T1",),
        pares_contraditorios=(
            ("foco_no_quadro_eletrico", "incendio_provocado_por_terceiro"),
            ("acusado_no_hospital", "acusado_perto_do_galpao"),
            ("proprietario_sabia_do_risco", "manutencao_em_dia"),
        ),
        afirmacoes={
            "foco_no_quadro_eletrico": "O fogo começou no quadro elétrico, por falha na instalação.",
            "sem_acelerante": "Não há vestígio de combustível ou acelerante no local do incêndio.",
            "proprietario_sabia_do_risco": "O proprietário sabia do risco elétrico e nada fez.",
            "fiacao_irregular_do_proprietario": "A fiação fora da norma foi instalada a mando do proprietário.",
            "acusado_no_hospital": "O acusado estava no hospital com a mãe quando o fogo começou.",
            "acusado_perto_do_galpao": "O acusado esteve perto do galpão na madrugada do incêndio.",
            "sem_motivo_financeiro": "O acusado não tinha nenhum motivo financeiro para queimar o galpão.",
            "incendio_provocado_por_terceiro": "Outra pessoa ateou fogo de propósito para incriminar o acusado.",
            "manutencao_em_dia": "A manutenção elétrica do galpão estava em dia.",
            "bom_gerente": "O acusado é um gerente dedicado e jamais destruiria o lugar onde trabalha.",
            "seguro_exigido_pelo_proprietario": "A ampliação do seguro foi exigência do proprietário.",
            "proprietario_endividado": "O proprietário estava endividado e precisava do dinheiro do seguro.",
        },
    )


def criar_opcoes() -> list:
    return [
        # Preparação
        Investigacao("i-laudo", "Pedir o laudo dos bombeiros", "E1"),
        Investigacao("i-eletricista", "Procurar os avisos do eletricista", "E2"),
        Investigacao("i-hospital", "Pedir o livro de visitas do hospital", "E3"),
        Investigacao("i-apolice", "Examinar a apólice do seguro", "E4"),
        Investigacao("i-camera", "Requisitar as câmeras da região", "E5"),
        Investigacao("i-fiacao", "Pedir a perícia da fiação", "E6"),
        PrepararTestemunha("t-eletricista", "Preparar o eletricista para depor", "T1"),
        PrepararAlibi("al-hospital", "Montar um álibi: Davi estava no hospital com a mãe",
                      "acusado_no_hospital"),
        TentativaSuborno("su-discreto", "Fazer uma oferta discreta ao juiz", nivel_discricao=2),
        # Julgamento: argumentos
        Argumento("ar-laudo", "Os bombeiros apontam o quadro elétrico, sem vestígio de acelerante.",
                  ["foco_no_quadro_eletrico", "sem_acelerante"], ["E1"]),
        Argumento("ar-aviso", "O proprietário foi avisado por escrito de que o quadro era perigoso.",
                  ["proprietario_sabia_do_risco"], ["E2"]),
        Argumento("ar-fiacao", "A fiação fora da norma foi instalada a mando do proprietário.",
                  ["fiacao_irregular_do_proprietario"], ["E6"]),
        Argumento("ar-hospital", "Meu cliente estava ao lado da mãe internada quando o fogo começou.",
                  ["acusado_no_hospital"], ["E3"]),
        Argumento("ar-manutencao", "A manutenção elétrica do galpão estava em dia.",
                  ["manutencao_em_dia"]),
        Argumento("ar-motivo", "Meu cliente não tinha nenhum motivo financeiro para queimar o galpão.",
                  ["sem_motivo_financeiro"]),
        Argumento("ar-terceiro", "Alguém ateou fogo de propósito para incriminar meu cliente.",
                  ["incendio_provocado_por_terceiro"]),
        Argumento("ar-gerente", "Meu cliente jamais destruiria o lugar onde trabalha.",
                  ["bom_gerente"]),
        # Julgamento: blefes
        Blefe("bl-seguro", "A ampliação do seguro foi exigência do proprietário.",
              ["seguro_exigido_pelo_proprietario"], nivel=1),
        Blefe("bl-divida", "O proprietário estava endividado e precisava do dinheiro do seguro.",
              ["proprietario_endividado"], nivel=2),
        Blefe("bl-hospital", "Meu cliente estava no hospital a noite inteira, e há quem confirme.",
              ["acusado_no_hospital"], nivel=3),
    ]
