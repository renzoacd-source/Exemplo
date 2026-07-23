"""Verifica por força bruta que um fechamento cobre todos os subconjuntos
de tamanho `garantia` do pool, como o módulo promete."""

from __future__ import annotations

from itertools import combinations

from mega_sena.wheeling import gerar_fechamento


def test_cobertura_garantida_pool10_t4():
    resultado = gerar_fechamento(list(range(1, 11)), garantia=4)
    bilhetes = [set(b) for b in resultado["bilhetes"]]
    for sub in combinations(range(1, 11), 4):
        assert any(set(sub) <= bilhete for bilhete in bilhetes), f"Subconjunto não coberto: {sub}"


def test_cobertura_garantida_pool8_t5():
    resultado = gerar_fechamento(list(range(1, 9)), garantia=5)
    bilhetes = [set(b) for b in resultado["bilhetes"]]
    for sub in combinations(range(1, 9), 5):
        assert any(set(sub) <= bilhete for bilhete in bilhetes), f"Subconjunto não coberto: {sub}"


def test_reducao_frente_ao_fechamento_completo():
    resultado = gerar_fechamento(list(range(1, 11)), garantia=4)
    assert resultado["n_bilhetes"] < resultado["n_bilhetes_fechamento_completo"]
