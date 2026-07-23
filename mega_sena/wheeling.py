"""Sistemas de fechamento (wheeling): cobertura combinatória.

IMPORTANTE — o que um fechamento faz e o que não faz:
Um fechamento NÃO aumenta a probabilidade de acertar a sena com um único
bilhete — essa probabilidade (1 em 50.063.860) é fixa e idêntica para
qualquer combinação de 6 dezenas, sempre. O que um fechamento faz é
matemática de garantia condicional: dado um conjunto ("pool") de `k`
dezenas escolhidas por você, ele gera o menor conjunto de bilhetes (todos
subconjuntos de 6 dezenas do pool) tal que, SE pelo menos `t` das dezenas
realmente sorteadas estiverem dentro do seu pool, pelo menos um dos seus
bilhetes terá no mínimo `t` acertos. É uma ferramenta de gestão de risco e
cobertura entre várias apostas — o custo (nº de bilhetes × preço) cresce
proporcionalmente, então o retorno esperado por real gasto não muda.

O algoritmo abaixo é uma heurística gulosa (greedy set cover) sobre o
problema de cobertura: cobre todos os subconjuntos de tamanho `t` do pool
usando o menor número possível de bilhetes de 6 dezenas. Não é
necessariamente o mínimo absoluto (o problema geral de covering design é
NP-difícil; o mínimo exato para casos pequenos está tabulado em bases como
o La Jolla Covering Repository), mas a garantia matemática do resultado é
exata e verificável.
"""

from __future__ import annotations

from itertools import combinations


def gerar_fechamento(pool: list[int], garantia: int, tamanho_bilhete: int = 6) -> dict:
    """Gera um fechamento sobre `pool` garantindo `garantia` acertos caso
    pelo menos `garantia` das dezenas sorteadas estejam no pool.

    Retorna dict com os bilhetes gerados e estatísticas de cobertura.
    """
    pool = sorted(set(pool))
    k = len(pool)
    if not (2 <= garantia <= tamanho_bilhete <= k):
        raise ValueError("Requer 2 <= garantia <= tamanho_bilhete <= len(pool)")

    universo = set(combinations(pool, garantia))
    candidatos = list(combinations(pool, tamanho_bilhete))

    cobertura = {
        candidato: set(combinations(candidato, garantia)) for candidato in candidatos
    }

    nao_coberto = set(universo)
    bilhetes_escolhidos: list[tuple[int, ...]] = []

    while nao_coberto:
        melhor = max(candidatos, key=lambda c: len(cobertura[c] & nao_coberto))
        ganho = cobertura[melhor] & nao_coberto
        if not ganho:
            break
        bilhetes_escolhidos.append(melhor)
        nao_coberto -= ganho

    fechamento_completo = len(list(combinations(pool, tamanho_bilhete)))

    return {
        "pool": pool,
        "garantia": garantia,
        "tamanho_bilhete": tamanho_bilhete,
        "bilhetes": [list(b) for b in bilhetes_escolhidos],
        "n_bilhetes": len(bilhetes_escolhidos),
        "n_bilhetes_fechamento_completo": fechamento_completo,
        "reducao_pct": 100 * (1 - len(bilhetes_escolhidos) / fechamento_completo) if fechamento_completo else 0.0,
    }
