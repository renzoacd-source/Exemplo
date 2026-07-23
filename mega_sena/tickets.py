"""Cronograma de crescimento de bilhetes: dobra a cada sorteio até um teto."""

from __future__ import annotations


def tickets_no_sorteio(indice_sorteio: int, inicial: int = 10, teto: int = 100_000) -> int:
    """Quantidade de bilhetes comprados no sorteio `indice_sorteio` (0-based).

    Cresce geometricamente (dobra a cada sorteio) a partir de `inicial` até
    atingir `teto`, quando estabiliza. Sem o teto, o crescimento geométrico
    tornaria a simulação literalmente impossível de executar: 10 * 2^n já
    ultrapassa o número estimado de átomos no universo observável (~1e80)
    por volta do sorteio 270 — muito antes de chegarmos a 10.000.
    """
    if indice_sorteio < 0:
        raise ValueError("indice_sorteio deve ser >= 0")
    valor = inicial * (2 ** indice_sorteio)
    return min(valor, teto)


def sorteio_do_teto(inicial: int = 10, teto: int = 100_000) -> int:
    """Índice do primeiro sorteio em que o crescimento geométrico atinge o teto."""
    indice = 0
    while inicial * (2 ** indice) < teto:
        indice += 1
    return indice
