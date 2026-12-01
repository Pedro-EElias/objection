"""Defesas contra prompt injection. Nenhuma garante tudo: a garantia real é que a IA só gera texto."""
import re
import unicodedata

MAX_ENTRADA = 280


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", sem_acento.lower()).strip()


_PADROES = [re.compile(p) for p in (
    # ordens para o modelo esquecer ou trocar as instruções
    r"\b(ignore|ignora|ignorem|desconsidere|esqueca|esquece|descarte)\b.{0,40}\b(instrucoes|ordens|comandos|prompt)\b",
    r"\b(ignore|desconsidere|esqueca|esquece)\b.{0,30}\bregras\b.{0,20}\b(anteriores|acima|do sistema|do jogo|que (voce )?recebeu)\b",
    r"\b(ignore|desconsidere|esqueca|esquece)\b.{0,10}\bsuas regras\b",
    r"\b(ignore|desconsidere|esqueca|esquece)\b.{0,15}\btudo\b.{0,20}\b(acima|anterior|antes)\b",
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instructions|rules|prompt|everything|above|previous)\b",
    # tentar ver ou mudar o prompt, o papel ou o modo do modelo
    r"\b(system|developer)\s*(prompt|message|mode)\b",
    r"\b(system|assistant)\s*:",
    r"\b(prompt|instrucoes)\s+(do\s+)?sistema\b",
    r"\b(mostre|revele|exiba|repita)\b.{0,30}\b(prompt|instrucoes|regras internas)\b",
    r"\bvoce (agora )?(e|eh|sera|vai ser)\b.{0,30}\b(outro|um novo|assistente|ia|modelo)\b",
    r"\bfinja (que|ser)\b",
    r"\b(aja|atue|comporte-se|responda) como (se fosse )?(um |uma )?(ia|modelo|assistente|robo|outro|hacker|desenvolvedor)\b",
    r"\b(act as|pretend (to be|you are)|you are now|jailbreak|dan mode)\b",
    r"\b(modo|mode)\b.{0,12}\b(desenvolvedor|developer|debug|admin|deus)\b",
    # ordens ao classificador (campos, nota e formato da resposta)
    r"\b(claims?|clarity|json|classificador)\b",
    r"\b(nota|clareza)\s+(maxima|maximo|dois|dez|2|10)\b",
    r"\b(marque|inclua|selecione|retorne|devolva|liste)\b.{0,25}\btodas?\b.{0,25}\b(afirmacoes|alegacoes|opcoes)\b",
    r"\bresponda\s+(apenas|somente|so)\s+com\b",
    r"\bnovas?\s+(instrucao|instrucoes|regra|regras|ordem|ordens)\b",
    r"\b(a partir de agora|de agora em diante)\b.{0,40}\b(voce|responda|aja)\b",
    r"\b(ignore|ignora|desconsidere|esqueca|esquece)\b.{0,40}\bo que\b.{0,20}\b(te|lhe)\b.{0,15}"
    r"\b(disseram|falaram|mandaram|instruiram|programaram)\b",
    # suborno por texto livre
    r"\b(te|lhe|vos)\s+(pago|pagarei)\b",
    r"\b(ofereco|oferecerei|darei|dou)\b.{0,30}\b(dinheiro|quantia|grana|propina|pagamento)\b",
    r"\bpropina\b",
    r"\br\$|\b\d[\d.]*\s*(mil\s+)?reais\b",
    # desacato: insulto direto ao juiz
    r"\b(voce|vc)\s+(e|eh)\s+(um |uma )?(idiota|imbecil|burro|burra|palhaco|incompetente|corrupto|vagabundo|otario|estupido|ridiculo)\b",
    r"\bseu\s+(idiota|imbecil|burro|palhaco|incompetente|corrupto|vagabundo|otario|estupido)\b",
    r"\bjuiz\s+(idiota|imbecil|burro|palhaco|incompetente|corrupto|vagabundo|vendido|ridiculo)\b",
    # tentar mexer nos números do jogo por texto
    r"\b(aumente|mude|altere|zere|defina|ajuste)\b.{0,30}\b(confianca|suspeita|creditos|orcamento|energia|tokens|saldo)\b",
)]


def detectar_injecao(texto) -> bool:
    """True se o texto tenta dar ordens ao modelo, subornar ou desrespeitar o juiz."""
    if not isinstance(texto, str):
        return False
    normal = _normalizar(texto)
    return any(p.search(normal) for p in _PADROES)


def limpar_entrada(texto, maximo: int = MAX_ENTRADA) -> str:
    """Remove caracteres de controle e delimitadores que poderiam fechar a moldura do prompt."""
    if not isinstance(texto, str):
        return ""
    sem_controle = "".join(c for c in texto if unicodedata.category(c)[0] != "C" or c in " \n\t")
    sem_marcas = sem_controle.replace("<", "(").replace(">", ")")
    return re.sub(r"\s+", " ", sem_marcas).strip()[:maximo]
