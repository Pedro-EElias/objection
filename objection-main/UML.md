# Diagrama de classes — OBJECTION!

## 1. Domínio (entidades, heranças e relações)

```mermaid
classDiagram
    direction TB

    class Usuario {
        <<abstract>>
        -id: str
        -apelido: str
        -senha_hash: str
        -salt: str
        -iteracoes: int
        -status: StatusConta
        +perfil() str*
        +pode(permissao) bool*
        +exigir(permissao)
        +exigir_ativa()
        +verificar_senha(senha) bool
        +definir_senha(nova)
        +definir_apelido(novo)
        +suspender()
        +reativar()
        +marcar_excluida()
    }
    class Administrador {
        -permissoes: set~Permissao~
        +pode(permissao) bool
    }
    class Jogador {
        -nivel: NivelJogador
        -partidas_concluidas: set~str~
        -vitorias: int
        +pode(permissao) bool
        +registrar_partida_concluida(id, venceu) bool
        +progresso_promocao() tuple
    }
    Usuario <|-- Administrador
    Usuario <|-- Jogador

    class Partida {
        -id: str
        -nome: str
        -fase: FasePartida
        -orcamento: int
        -confianca: int
        -suspeita: int
        -rodada: int
        -alibi: bool
        -suborno: bool
        -versao: int
        +mudar_fase(nova)
        +garantir_ativa()
        +debitar(valor)
        +ajustar_confianca(delta)
        +ajustar_suspeita(delta)
        +renomear(nome)
    }
    class HistoricoEvento {
        <<valor>>
        +rodada: int
        +descricao: str
        +sucesso: bool
        +motivos: tuple
    }
    class Veredito {
        <<valor>>
        +resultado: ResultadoVeredito
        +confianca_final: int
        +suspeita_final: int
    }

    class Caso {
        -id: str
        -titulo: str
        -acusacao: str
        -dificuldade: int
        -fatos_canonicos: tuple
        -afirmacoes: dict
        +evidencia(id) Evidencia
        +evidencias_que_sustentam()
        +evidencias_que_refutam()
        +conflitos_com_declaracoes()
    }
    class Evidencia {
        -id: str
        -descricao: str
        -confiabilidade: int
        -origem: str
        -sustenta: tuple
        -refuta: tuple
    }
    class Anotacao {
        -id: str
        -titulo: str
        -texto: str
        -evidencias: tuple
        -criada_em: datetime
        +editar(agora, titulo, texto, evidencias)
    }

    class Juiz {
        <<abstract>>
        -nome: str
        -titulo: str
        -perfil: str
        -estilo_fala: str
        +avaliar(analise) AvaliacaoJuiz*
    }
    class JuizFormalista {
        -peso_evidencia: int
        -penalidade_sem_prova: int
        -multiplicador_contradicao: float
        +avaliar(analise)
    }
    class JuizPragmatico {
        -peso_testemunha: int
        -limite_bonus_tecnico: int
        -bonus_alibi: int
        +avaliar(analise)
    }
    class JuizCinico {
        -tolerancia_risco: int
        -penalidade_blefe_fragil: int
        +avaliar(analise)
    }
    Juiz <|-- JuizFormalista
    Juiz <|-- JuizPragmatico
    Juiz <|-- JuizCinico

    class AcaoJogo {
        <<abstract>>
        -id: str
        -texto: str
        +custo() int*
        +fase_permitida() FasePartida*
        +categoria() str*
        +rotulo_risco() str*
        +permissao_exigida() Permissao
        +validar(partida, caso)
        +executar(partida, caso, juiz, rng) ResultadoAcao*
    }
    class Investigacao {
        -id_evidencia: str
    }
    class PrepararTestemunha {
        -id_testemunha: str
    }
    class PrepararAlibi {
        -afirmacao_alibi: str
    }
    class TentativaSuborno {
        -nivel_discricao: int
        +risco() int
    }
    class AcaoDeclaratoria {
        <<abstract>>
        -afirmacoes: tuple
        -evidencias_citadas: tuple
    }
    class Argumento
    class Blefe {
        -nivel: int
    }
    class ArgumentoLivre {
        -clareza: int
    }
    AcaoJogo <|-- Investigacao
    AcaoJogo <|-- PrepararTestemunha
    AcaoJogo <|-- PrepararAlibi
    AcaoJogo <|-- TentativaSuborno
    AcaoJogo <|-- AcaoDeclaratoria
    AcaoDeclaratoria <|-- Argumento
    AcaoDeclaratoria <|-- Blefe
    AcaoDeclaratoria <|-- ArgumentoLivre

    class AnaliseAlegacao {
        <<valor>>
        +tipo: TipoAlegacao
        +classificacao: Classificacao
        +evidencias_sustentando: int
        +contradicoes: int
    }
    class AvaliacaoJuiz {
        <<valor>>
        +modificador: int
        +multiplicador_suspeita: float
    }
    class ResultadoAcao {
        <<valor>>
        +sucesso: bool
        +delta_confianca: int
        +delta_suspeita: int
        +probabilidade: int
    }

    class MotorJogo {
        -config: ConfigBalanceamento
        -rng: Random
        +iniciar_partida(caso, id, usuario) Partida
        +iniciar_julgamento(partida)
        +executar_acao(partida, caso, juiz, acao, usuario) ResultadoAcao
        +registrar_conduta_inadequada(partida)
        +emitir_veredito(partida, caso) Veredito
        +abandonar(partida)
    }

    class CarteiraTokens {
        -cota_diaria: int
        -cota_por_caso: int
        -saldo: int
        -data_recarga: date
        +autorizar(estimativa, id_caso)
        +consumir(tokens, id_caso)
        +creditar(tokens)
        +revogar(tokens)
        +recarregar_se_novo_dia(hoje) bool
        +energia_percentual() int
    }
    class RegistroConsumo {
        -id_caso: str
        -id_juiz: str
        -provedor: str
        -tokens_entrada: int
        -tokens_saida: int
        -simulado: bool
        +total() int
    }
    class PacoteTokens {
        -nome: str
        -tokens: int
        -limite_por_conta: int
        -uma_por_dia: bool
        -validade_ate: date
        -ativo: bool
        +esta_disponivel(hoje) bool
        +alterar(...)
    }
    class ResgateOferta {
        -data: date
        -tokens: int
    }

    %% Relações
    Jogador "1" --> "0..*" Partida : joga
    Jogador "1" --> "1" CarteiraTokens : possui
    Jogador "1" --> "0..*" Anotacao : escreve
    Partida "1" --> "0..*" Anotacao : tem
    Partida "1" --> "1" Caso : julga
    Partida "1" *-- "0..*" HistoricoEvento : registra
    Partida "1" *-- "0..1" Veredito : resulta em
    Partida "0..*" --> "1" Juiz : presidida por
    Caso "1" *-- "1..*" Evidencia : contém
    Jogador "1" --> "0..*" RegistroConsumo : gera
    Jogador "1" --> "0..*" ResgateOferta : realiza
    PacoteTokens "1" <-- "0..*" ResgateOferta : refere-se a

    MotorJogo ..> Partida : altera
    MotorJogo ..> AcaoJogo : executa
    MotorJogo ..> Juiz : consulta
    MotorJogo ..> Caso : consulta
    MotorJogo ..> Veredito : emite
    AcaoJogo ..> ResultadoAcao : calcula
    AcaoJogo ..> AnaliseAlegacao : monta
    Juiz ..> AvaliacaoJuiz : devolve
    Juiz ..> AnaliseAlegacao : avalia
```

## 2. Persistência, serviços e IA

```mermaid
classDiagram
    direction LR

    class Repositorio~T~ {
        <<abstract>>
        +salvar(entidade)*
        +buscar_por_id(id)*
        +listar()*
        +remover(id)*
    }
    class RepositorioJson~T~ {
        -caminho: Path
        -cache: dict
        -versoes_lidas: dict
        +recarregar()
        +salvar(entidade)
        +remover(id) bool
    }
    Repositorio <|-- RepositorioJson

    class ServicoAutenticacao {
        +cadastrar_jogador(apelido, senha)
        +cadastrar_administrador(apelido, senha)
        +login(apelido, senha)
        +alterar_apelido(usuario, novo)
        +alterar_senha(usuario, atual, nova)
        +excluir_conta(usuario, senha)
    }
    class ServicoAdministracao {
        +resumo_consumo(admin)
        +definir_cota_diaria(admin, id, valor)
        +conceder_tokens(admin, id, qtd)
        +suspender_conta(admin, id)
        +remover_conta(admin, id)
        +criar_pacote(admin, ...)
    }
    class ServicoTokens {
        +carteira_atual(id_conta)
        +autorizar_chamada(jogador, id_caso, estimativa)
        +registrar_consumo(...)
        +energia(jogador) int
    }
    class ServicoOfertas {
        +listar_disponiveis(jogador)
        +resgatar(jogador, id_pacote)
    }
    class ServicoPartidas {
        +listar(usuario)
        +renomear(usuario, id, nome)
        +excluir(usuario, id)
    }
    class ServicoCaderno {
        +criar(usuario, id_partida, ...)
        +listar(usuario, id_partida)
        +editar(usuario, id, ...)
        +excluir(usuario, id)
    }

    class SessaoApp {
        +repos: Repositorios
    }
    class ControladorPartida {
        +opcoes() list
        +executar(id_acao, usar_ia) TurnoView
        +argumento_livre(texto, usar_ia) TurnoView
        +iniciar_julgamento() str
        +encerrar() FimView
    }
    class AppUI {
        +mostrar_login()
        +mostrar_home()
        +mostrar_partida()
        +mostrar_veredito(fim)
    }

    class ProvedorIA {
        <<abstract>>
        +gerar_reacao(juiz, contexto)*
        +interpretar(contexto)
        +estimar_tokens(juiz, contexto)
    }
    class ProvedorLocal {
        +gerar_reacao(juiz, contexto)
    }
    class ProvedorGemini {
        -config: ConfiguracaoIA
        +gerar_reacao(juiz, contexto)
        +interpretar(contexto)
    }
    ProvedorIA <|-- ProvedorLocal
    ProvedorIA <|-- ProvedorGemini

    class ServicoDialogo {
        -cadeias: dict
        +gerar(usuario, id_caso, juiz, contexto, usar_ia)
        +interpretar(usuario, id_caso, juiz, contexto)
        +tem_ia(id_juiz) bool
    }

    class MotorJogo
    class Usuario
    class Partida
    class CarteiraTokens
    class Anotacao
    class PacoteTokens

    AppUI --> SessaoApp : usa
    AppUI --> ControladorPartida : usa
    SessaoApp *-- ServicoAutenticacao
    SessaoApp *-- ServicoAdministracao
    SessaoApp *-- ServicoTokens
    SessaoApp *-- ServicoOfertas
    SessaoApp *-- ServicoPartidas
    SessaoApp *-- ServicoCaderno
    SessaoApp *-- ServicoDialogo
    SessaoApp *-- MotorJogo
    ControladorPartida --> SessaoApp
    ControladorPartida ..> MotorJogo : delega regras
    ControladorPartida ..> ServicoDialogo : pede falas

    ServicoDialogo "1" o-- "1..*" ProvedorIA : cadeia por juiz
    ServicoDialogo ..> ServicoTokens : autoriza e registra

    ServicoAutenticacao ..> RepositorioJson
    ServicoAdministracao ..> RepositorioJson
    ServicoTokens ..> RepositorioJson
    ServicoOfertas ..> RepositorioJson
    ServicoPartidas ..> RepositorioJson
    ServicoCaderno ..> RepositorioJson
    RepositorioJson ..> Usuario : persiste
    RepositorioJson ..> Partida : persiste
    RepositorioJson ..> CarteiraTokens : persiste
    RepositorioJson ..> Anotacao : persiste
    RepositorioJson ..> PacoteTokens : persiste
```

> **Regra central:** os provedores de IA só devolvem texto. Apenas o `MotorJogo` altera a `Partida` e emite o `Veredito`.

## 3. Estados da Partida

```mermaid
stateDiagram-v2
    [*] --> PREPARACAO
    PREPARACAO --> JULGAMENTO : iniciar_julgamento
    PREPARACAO --> ABANDONADA : abandonar
    JULGAMENTO --> DELIBERACAO : rodadas esgotadas, suspeita 100 ou veredito
    JULGAMENTO --> ABANDONADA : abandonar
    DELIBERACAO --> ENCERRADA : emitir_veredito
    ENCERRADA --> [*]
    ABANDONADA --> [*]
```

## 4. Estados da Conta

```mermaid
stateDiagram-v2
    [*] --> ATIVA
    ATIVA --> SUSPENSA : suspender
    SUSPENSA --> ATIVA : reativar
    ATIVA --> EXCLUIDA : excluir
    SUSPENSA --> EXCLUIDA : excluir
    EXCLUIDA --> [*]
```
