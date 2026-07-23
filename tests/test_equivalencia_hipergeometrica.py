"""Confirma que o atalho hipergeométrico (usado para escalar a 1 bilhão de
bilhetes) é estatisticamente equivalente a gerar bilhetes explícitos e
contar a interseção com o sorteio — a mesma distribuição, duas formas de
amostrar."""

from __future__ import annotations

import numpy as np
from scipy import stats

from mega_sena.draw import sortear_dezenas
from mega_sena.prizes import (
    contar_acertos_explicitos,
    gerar_bilhetes_explicitos,
    simular_acertos,
)


def test_distribuicoes_equivalentes():
    rng_a = np.random.default_rng(42)
    rng_b = np.random.default_rng(42)

    sorteio = sortear_dezenas(rng_a)
    n = 200_000

    acertos_atalho = simular_acertos(rng_a, n)

    bilhetes = gerar_bilhetes_explicitos(rng_b, n)
    acertos_explicitos = contar_acertos_explicitos(bilhetes, sorteio)

    # Agrupa em faixas 0,1,2,3,>=4: com n=200k, sena (6 acertos) tem
    # frequência esperada ~0.004 e geraria colunas vazias no teste qui-quadrado.
    def faixas(acertos):
        clip = np.clip(acertos, 0, 4)
        return np.bincount(clip, minlength=5)

    freq_atalho = faixas(acertos_atalho)
    freq_explicito = faixas(acertos_explicitos)

    # Teste qui-quadrado de duas amostras: não deve rejeitar H0 (mesma distribuição)
    contingencia = np.vstack([freq_atalho, freq_explicito])
    chi2, p, _, _ = stats.chi2_contingency(contingencia)
    assert p > 0.001, f"Distribuições divergem inesperadamente (p={p})"


def test_bilhetes_explicitos_sao_validos():
    rng = np.random.default_rng(7)
    bilhetes = gerar_bilhetes_explicitos(rng, 1000)
    assert bilhetes.shape == (1000, 6)
    assert (bilhetes.min() >= 1) and (bilhetes.max() <= 60)
    for linha in bilhetes[:50]:
        assert len(set(linha.tolist())) == 6
