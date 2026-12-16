# -*- coding: utf-8 -*-
"""
Tradutor de expressoes aritmeticas
Disciplina: Automatos e Linguagens Formais (DCA-3705) - UFRN
 
Etapas:
  1. Analise lexica    -> tokeniza a entrada usando RegEx
  2. Analise sintatica -> parser LL(1) (descida recursiva) sobre a gramatica:
        E  -> T E'
        E' -> + T E' | e
        T  -> F T'
        T' -> * F T' | e
        F  -> ( E ) | id
  3. Calculo do valor  -> traducao dirigida pela sintaxe
 
Suporta inteiros nao negativos e, como extra, numeros em ponto flutuante.
"""
 
import re
 
 
# ---------------------------------------------------------------------------
# 1) ANALISE LEXICA
# ---------------------------------------------------------------------------
 
# Especificacao dos tokens via RegEx.
# NUMERO aceita inteiro (\d+) e ponto flutuante (\d+\.\d+) -> ponto extra.
ESPEC_TOKENS = [
    ("NUMERO", r"\d+\.\d+|\d+"),   # id: inteiro nao negativo ou ponto flutuante
    ("MAIS",   r"\+"),
    ("VEZES",  r"\*"),
    ("AESQ",   r"\("),
    ("ADIR",   r"\)"),
    ("ESPACO", r"\s+"),
]
 
REGEX_MESTRE = re.compile(
    "|".join(f"(?P<{nome}>{padrao})" for nome, padrao in ESPEC_TOKENS)
)
 
 
class ErroLexico(Exception):
    pass
 
 
class ErroSintatico(Exception):
    pass
 
 
class Token:
    def __init__(self, tipo, valor, pos):
        self.tipo = tipo
        self.valor = valor
        self.pos = pos
 
    def __repr__(self):
        return f"Token({self.tipo}, {self.valor!r})"
 
 
def analisar_lexico(texto):
    """Transforma a string de entrada em uma lista de tokens.
    Lanca ErroLexico se encontrar um caractere invalido."""
    tokens = []
    pos = 0
    while pos < len(texto):
        m = REGEX_MESTRE.match(texto, pos)
        if not m:
            raise ErroLexico(f"caractere invalido {texto[pos]!r} na posicao {pos}")
        tipo = m.lastgroup
        lexema = m.group()
        if tipo != "ESPACO":                     # ignora espacos em branco
            if tipo == "NUMERO":
                valor = float(lexema) if "." in lexema else int(lexema)
                tokens.append(Token("NUMERO", valor, pos))
            else:
                tokens.append(Token(tipo, lexema, pos))
        pos = m.end()
    tokens.append(Token("FIM", None, pos))       # marcador de fim de entrada ($)
    return tokens
 
 
# ---------------------------------------------------------------------------
# 2) e 3) ANALISE SINTATICA LL(1) + CALCULO DO VALOR
# ---------------------------------------------------------------------------
 
class Parser:
    """Parser por descida recursiva (LL(1)) que tambem calcula o valor.
        E  -> T E'
        E' -> + T E' | e
        T  -> F T'
        T' -> * F T' | e
        F  -> ( E ) | id
    """
 
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
 
    @property
    def atual(self):
        return self.tokens[self.i]
 
    def consumir(self, tipo):
        if self.atual.tipo != tipo:
            raise ErroSintatico(
                f"esperado {tipo}, encontrado {self.atual.tipo} "
                f"({self.atual.valor!r}) na posicao {self.atual.pos}"
            )
        tok = self.atual
        self.i += 1
        return tok
 
    def analisar(self):
        valor = self.E()
        if self.atual.tipo != "FIM":
            raise ErroSintatico(
                f"token inesperado {self.atual.valor!r} na posicao {self.atual.pos}"
            )
        return valor
 
    # E -> T E'
    def E(self):
        v = self.T()
        return self.E_linha(v)
 
    # E' -> + T E' | e
    def E_linha(self, herdado):
        if self.atual.tipo == "MAIS":
            self.consumir("MAIS")
            v = self.T()
            return self.E_linha(herdado + v)
        return herdado                            # producao vazia (epsilon)
 
    # T -> F T'
    def T(self):
        v = self.F()
        return self.T_linha(v)
 
    # T' -> * F T' | e
    def T_linha(self, herdado):
        if self.atual.tipo == "VEZES":
            self.consumir("VEZES")
            v = self.F()
            return self.T_linha(herdado * v)
        return herdado                            # producao vazia (epsilon)
 
    # F -> ( E ) | id
    def F(self):
        if self.atual.tipo == "AESQ":
            self.consumir("AESQ")
            v = self.E()
            self.consumir("ADIR")
            return v
        if self.atual.tipo == "NUMERO":
            return self.consumir("NUMERO").valor
        raise ErroSintatico(
            f"esperado '(' ou numero, encontrado {self.atual.valor!r} "
            f"na posicao {self.atual.pos}"
        )
 
 
# ---------------------------------------------------------------------------
# PROGRAMA PRINCIPAL (fica aguardando entradas)
# ---------------------------------------------------------------------------
 
def traduzir(entrada):
    tokens = analisar_lexico(entrada)
    return Parser(tokens).analisar()
 
 
def main():
    print("Tradutor de expressoes aritmeticas (soma, produto e parenteses).")
    print("Digite uma expressao, ou 'sair' para encerrar.\n")
    while True:
        try:
            entrada = input("expr> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if entrada.lower() in ("sair", "exit", "quit"):
            break
        if entrada == "":
            continue
        try:
            resultado = traduzir(entrada)
        except ErroLexico as e:
            print(f"  Erro lexico: {e}")
        except ErroSintatico as e:
            print(f"  Erro sintatico: {e}")
        else:
            print(f"  Expressao valida. Resultado = {resultado}")
 
 
if __name__ == "__main__":
    main()