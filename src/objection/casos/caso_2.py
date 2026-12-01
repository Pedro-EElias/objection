"""Caso 2: O Contrato Fantasma. Ficha canônica e opções do jogador."""
from objection.dominio.acao import (
    Argumento, Blefe, Investigacao, PrepararAlibi, PrepararTestemunha, TentativaSuborno,
)
from objection.dominio.caso import Caso
from objection.dominio.evidencia import Evidencia

ID = "caso-2"
SINOPSE = (
    "Rafael Borges, analista financeiro da Alvorada Engenharia, é acusado de fraudar um contrato "
    "de R$ 480 mil com uma empresa que nunca prestou serviço. O cadastro foi feito com o login dele, "
    "mas o pagamento foi aprovado pelo sócio-diretor."
)


def criar_caso() -> Caso:
    return Caso(
        id_caso=ID,
        titulo="O Contrato Fantasma",
        acusacao="Fraude documental e desvio de R$ 480 mil da Alvorada Engenharia.",
        dificuldade=2,
        confianca_minima_vitoria=85,
        suspeita_maxima_vitoria=45,
        fatos_canonicos=(
            "A Alvorada Engenharia pagou R$ 480 mil à Terra Nova Serviços em 15 de março.",
            "A Terra Nova foi aberta três dias antes da assinatura do contrato e não prestou serviço algum.",
            "O contrato foi cadastrado no sistema financeiro com o login de Rafael Borges.",
            "O pagamento foi aprovado pelo sócio-diretor, Marcelo Tavares.",
        ),
        evidencias=[
            Evidencia("E1", "Log do sistema: o contrato foi cadastrado com o login de Rafael às 22h40, "
                            "pelo computador da sala da diretoria.",
                      85, "Sistema financeiro",
                      sustenta=("terminal_da_diretoria", "login_usado_por_outra_pessoa"),
                      refuta=("acusado_cadastrou_o_contrato",)),
            Evidencia("E2", "Junta comercial: a Terra Nova tem como única sócia uma pessoa sem renda "
                            "declarada e endereço de caixa postal.",
                      75, "Registro público", sustenta=("terra_nova_de_fachada",)),
            Evidencia("E3", "Extratos bancários: nenhum valor ligado à Terra Nova entrou nas contas "
                            "de Rafael.",
                      80, "Perícia contábil", sustenta=("sem_dinheiro_na_conta",)),
            Evidencia("E4", "E-mails: Rafael pediu a Marcelo a senha de aprovação \"para adiantar o "
                            "fechamento do contrato\".",
                      80, "Comunicações",
                      sustenta=("agiu_por_ordem_do_diretor",), refuta=("desconhecia_o_contrato",)),
            Evidencia("E5", "Rastreio bancário: o dinheiro passou pela Terra Nova e seguiu para uma "
                            "empresa de participações em nome de Marcelo.",
                      90, "Perícia contábil",
                      sustenta=("diretor_beneficiado",)),
        ],
        testemunhas=("T1",),
        pares_contraditorios=(
            ("login_usado_por_outra_pessoa", "acusado_cadastrou_o_contrato"),
            ("desconhecia_o_contrato", "agiu_por_ordem_do_diretor"),
            ("acusado_em_jantar_familiar", "acusado_cadastrou_o_contrato"),
        ),
        afirmacoes={
            "login_usado_por_outra_pessoa": "Outra pessoa usou o login do acusado para cadastrar o contrato.",
            "terminal_da_diretoria": "O cadastro foi feito no computador da sala da diretoria, não no do acusado.",
            "sem_dinheiro_na_conta": "Nenhum centavo do pagamento chegou às contas do acusado.",
            "terra_nova_de_fachada": "A Terra Nova era uma empresa de fachada, criada só para receber o pagamento.",
            "diretor_beneficiado": "O dinheiro terminou numa empresa ligada ao sócio-diretor.",
            "desconhecia_o_contrato": "O acusado nem sabia que esse contrato existia.",
            "agiu_por_ordem_do_diretor": "O acusado apenas cumpriu uma ordem do sócio-diretor.",
            "acusado_cadastrou_o_contrato": "O próprio acusado cadastrou o contrato por vontade própria.",
            "acusado_em_jantar_familiar": "O acusado estava num jantar de família na hora do cadastro.",
            "bom_funcionario": "O acusado tem dez anos de casa e nenhum registro de falta grave.",
            "senha_exposta_na_diretoria": "A senha do acusado ficava anotada à vista na sala da diretoria.",
            "diretor_ja_usou_fachadas": "O sócio-diretor já usou empresas de fachada em outras ocasiões.",
        },
    )


def criar_opcoes() -> list:
    return [
        # Preparação
        Investigacao("i-log", "Requisitar o log do sistema financeiro", "E1"),
        Investigacao("i-junta", "Consultar o registro da Terra Nova na junta comercial", "E2"),
        Investigacao("i-extrato", "Pedir a perícia dos extratos do cliente", "E3"),
        Investigacao("i-emails", "Examinar os e-mails do cliente", "E4"),
        Investigacao("i-rastreio", "Pedir o rastreio do dinheiro pago", "E5"),
        PrepararTestemunha("t-secretaria", "Preparar a secretária da diretoria para depor", "T1"),
        PrepararAlibi("al-jantar", "Montar um álibi: Rafael estava num jantar de família",
                      "acusado_em_jantar_familiar"),
        TentativaSuborno("su-discreto", "Fazer uma oferta discreta ao juiz", nivel_discricao=2),
        # Julgamento: argumentos
        Argumento("ar-terminal", "O cadastro saiu do computador da diretoria, com o login do meu cliente.",
                  ["terminal_da_diretoria", "login_usado_por_outra_pessoa"], ["E1"]),
        Argumento("ar-extrato", "Nenhum centavo do pagamento chegou às contas do meu cliente.",
                  ["sem_dinheiro_na_conta"], ["E3"]),
        Argumento("ar-fachada", "A Terra Nova é uma empresa de fachada, aberta só para receber o pagamento.",
                  ["terra_nova_de_fachada"], ["E2"]),
        Argumento("ar-destino", "O dinheiro foi parar numa empresa em nome do sócio-diretor.",
                  ["diretor_beneficiado"], ["E5"]),
        Argumento("ar-ordem", "Meu cliente só cumpriu uma ordem do sócio-diretor.",
                  ["agiu_por_ordem_do_diretor"], ["E4"]),
        Argumento("ar-desconhece", "Meu cliente nem sabia que esse contrato existia.",
                  ["desconhecia_o_contrato"]),
        Argumento("ar-casa", "Meu cliente tem dez anos de casa e nunca teve uma falta grave.",
                  ["bom_funcionario"]),
        # Julgamento: blefes
        Blefe("bl-senha", "A senha do meu cliente ficava anotada à vista na sala da diretoria.",
              ["senha_exposta_na_diretoria"], nivel=1),
        Blefe("bl-fachadas", "O sócio-diretor já usou outras empresas de fachada.",
              ["diretor_ja_usou_fachadas"], nivel=2),
        Blefe("bl-jantar", "Meu cliente jantava com a família na hora do cadastro, e há testemunhas.",
              ["acusado_em_jantar_familiar"], nivel=3),
    ]
