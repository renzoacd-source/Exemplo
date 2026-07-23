"""Análises estatísticas do estudo: uniformidade das dezenas sorteadas,
comparação empírico vs. teórico e busca por padrões nos bilhetes premiados."""

from __future__ import annotations

from math import comb

import numpy as np
from scipy import stats

from .draw import NUM_MAX, NUM_MIN

TOTAL_COMBINACOES = comb(60, 6)
PROB_SENA = 1 / TOTAL_COMBINACOES
PROB_QUINA = comb(6, 5) * comb(54, 1) / TOTAL_COMBINACOES
PROB_QUADRA = comb(6, 4) * comb(54, 2) / TOTAL_COMBINACOES


def frequencia_dezenas(sorteios: np.ndarray) -> np.ndarray:
    """Conta quantas vezes cada dezena (1..60) saiu ao longo de `sorteios`
    (array shape (n_sorteios, 6))."""
    freq = np.zeros(NUM_MAX - NUM_MIN + 1, dtype=np.int64)
    valores, contagens = np.unique(sorteios, return_counts=True)
    freq[valores - NUM_MIN] = contagens
    return freq


def teste_uniformidade(freq: np.ndarray) -> dict:
    """Teste qui-quadrado de aderência à distribuição uniforme.

    H0: todas as 60 dezenas têm a mesma probabilidade de saída.
    Se o estudo simula sorteios verdadeiramente aleatórios, esperamos
    p-valor alto (não rejeitar H0) — confirmando que não há dezena
    'favorecida' e, portanto, nenhum padrão de frequência a explorar.
    """
    resultado = stats.chisquare(freq)
    return {
        "estatistica_qui2": float(resultado.statistic),
        "graus_liberdade": len(freq) - 1,
        "p_valor": float(resultado.pvalue),
        "uniforme_a_5pct": bool(resultado.pvalue > 0.05),
    }


def comparar_empirico_teorico(total_tickets: int, total_sena: int, total_quina: int, total_quadra: int) -> dict:
    def linha(nome, total_obs, prob_teorica):
        esperado = total_tickets * prob_teorica
        prob_empirica = total_obs / total_tickets if total_tickets else 0.0
        return {
            "categoria": nome,
            "prob_teorica": prob_teorica,
            "prob_empirica": prob_empirica,
            "ocorrencias_observadas": total_obs,
            "ocorrencias_esperadas": esperado,
            "razao_obs_esperado": (total_obs / esperado) if esperado else None,
        }

    return {
        "total_tickets": total_tickets,
        "sena": linha("sena", total_sena, PROB_SENA),
        "quina": linha("quina", total_quina, PROB_QUINA),
        "quadra": linha("quadra", total_quadra, PROB_QUADRA),
    }


def teste_padrao_premiados(freq_premiados: np.ndarray, freq_todos: np.ndarray) -> dict:
    """Compara a distribuição de dezenas dentro dos bilhetes premiados
    (quadra ou melhor) com a distribuição em todos os bilhetes gerados.

    Se não houver nenhum padrão aprendível (como a matemática prevê para um
    sorteio justo), as duas distribuições devem ser estatisticamente
    indistinguíveis.
    """
    contingencia = np.vstack([freq_premiados, freq_todos - freq_premiados])
    chi2, p, dof, _ = stats.chi2_contingency(contingencia)
    n = contingencia.sum()
    graus_menor_dim = min(contingencia.shape) - 1
    cramer_v = float(np.sqrt(chi2 / (n * graus_menor_dim))) if n and graus_menor_dim else 0.0
    return {
        "estatistica_qui2": float(chi2),
        "graus_liberdade": int(dof),
        "p_valor": float(p),
        "cramer_v": cramer_v,
        "significativo_a_5pct": bool(p < 0.05),
        # Com amostras grandes, o teste qui-quadrado tem poder estatístico
        # altíssimo: qualquer desvio minúsculo (inclusive ruído esperado)
        # aparece como 'significativo'. Cramér's V mede o TAMANHO do efeito,
        # independente do tamanho da amostra: valores próximos de 0 (regra
        # prática: < 0.1) indicam associação desprezível na prática, mesmo
        # que p < 0.05 — ou seja, 'estatisticamente detectável' não é o
        # mesmo que 'útil para prever' ou 'explorável'.
        "efeito_desprezivel": bool(cramer_v < 0.1),
    }
