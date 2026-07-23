"""Contagem de acertos dos bilhetes contra o sorteio oficial.

Para volumes grandes (até ~1 bilhão de bilhetes no estudo completo), gerar
e comparar explicitamente cada bilhete de 6 dezenas seria proibitivo em
tempo e memória. Usamos um atalho matematicamente exato, não uma
aproximação: se um bilhete é um subconjunto de 6 dezenas escolhido
uniformemente ao acaso entre as 60, o número de dezenas que ele compartilha
com o sorteio (6 dezenas "boas" entre 60) segue exatamente uma distribuição
Hipergeométrica(N=60, K=6, n=6). Amostrar dessa distribuição é
estatisticamente indistinguível de gerar cada bilhete e contar a
interseção — é o mesmo processo aleatório, calculado de forma eficiente.
A equivalência é verificada em `tests/test_equivalencia_hipergeometrica.py`.
"""

from __future__ import annotations

import numpy as np

SENA, QUINA, QUADRA = 6, 5, 4


def simular_acertos(rng: np.random.Generator, n_bilhetes: int) -> np.ndarray:
    """Retorna um array com o nº de dezenas acertadas por cada um dos
    `n_bilhetes` bilhetes (bilhetes aleatórios uniformes de 6 dezenas)."""
    if n_bilhetes == 0:
        return np.empty(0, dtype=np.int64)
    return rng.hypergeometric(ngood=6, nbad=54, nsample=6, size=n_bilhetes)


def contar_premios(acertos: np.ndarray) -> dict[str, int]:
    return {
        "sena": int(np.sum(acertos == SENA)),
        "quina": int(np.sum(acertos == QUINA)),
        "quadra": int(np.sum(acertos == QUADRA)),
        "sem_premio": int(np.sum(acertos < QUADRA)),
    }


def gerar_bilhetes_explicitos(rng: np.random.Generator, n_bilhetes: int, qtd: int = 6, universo: int = 60) -> np.ndarray:
    """Gera `n_bilhetes` bilhetes explícitos (números reais de 1 a `universo`),
    vetorizado via truque de argsort: para cada bilhete, embaralha os
    `universo` números e toma os primeiros `qtd`. Cada bilhete é uma amostra
    uniforme válida de um subconjunto de tamanho `qtd`.
    """
    chaves = rng.random((n_bilhetes, universo))
    idx = np.argsort(chaves, axis=1)[:, :qtd] + 1  # dezenas de 1..universo
    idx.sort(axis=1)
    return idx


def contar_acertos_explicitos(bilhetes: np.ndarray, sorteio: np.ndarray) -> np.ndarray:
    """Conta, para cada linha de `bilhetes` (bilhetes explícitos), quantas
    dezenas coincidem com `sorteio`."""
    sorteio_set = np.zeros(61, dtype=bool)
    sorteio_set[sorteio] = True
    return sorteio_set[bilhetes].sum(axis=1)
