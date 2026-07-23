"""Geração do sorteio oficial (a 'roleta' de dezenas)."""

from __future__ import annotations

import numpy as np

NUM_MIN = 1
NUM_MAX = 60
DEZENAS_POR_SORTEIO = 6


def sortear_dezenas(rng: np.random.Generator, qtd: int = DEZENAS_POR_SORTEIO) -> np.ndarray:
    """Sorteia `qtd` dezenas distintas de 1 a 60, sem reposição, uniformemente.

    Equivale à extração física de bolas numeradas de uma urna: cada uma das
    C(60, qtd) combinações tem probabilidade idêntica.
    """
    dezenas = rng.choice(np.arange(NUM_MIN, NUM_MAX + 1), size=qtd, replace=False)
    dezenas.sort()
    return dezenas


def sortear_varios(rng: np.random.Generator, n_sorteios: int, qtd: int = DEZENAS_POR_SORTEIO) -> np.ndarray:
    """Realiza `n_sorteios` sorteios independentes. Retorna array (n_sorteios, qtd)."""
    resultado = np.empty((n_sorteios, qtd), dtype=np.int64)
    for i in range(n_sorteios):
        resultado[i] = sortear_dezenas(rng, qtd)
    return resultado
