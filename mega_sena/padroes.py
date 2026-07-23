"""Sub-estudo com bilhetes explícitos (números reais, não só contagem de
acertos) para responder diretamente: 'dá pra aprender algo com os bilhetes
premiados?'

Usa números explícitos numa amostra controlada de sorteios (em vez do
estudo completo de 10.000 sorteios, que usa o atalho hipergeométrico por
performance — ver mega_sena/prizes.py) para poder inspecionar quais
dezenas apareceram nos bilhetes que ganharam quadra, quina ou sena, e
comparar contra a distribuição de dezenas em todos os bilhetes gerados.
"""

from __future__ import annotations

import numpy as np

from .analysis import teste_padrao_premiados
from .draw import NUM_MAX, NUM_MIN, sortear_dezenas
from .prizes import QUADRA, contar_acertos_explicitos, gerar_bilhetes_explicitos


def estudo_padrao_premiados(rng: np.random.Generator, n_sorteios: int, bilhetes_por_sorteio: int) -> dict:
    n_dezenas = NUM_MAX - NUM_MIN + 1
    freq_premiados = np.zeros(n_dezenas, dtype=np.int64)
    freq_todos = np.zeros(n_dezenas, dtype=np.int64)

    total_sena = total_quina = total_quadra = 0
    amostra_exemplos: list[dict] = []

    for i in range(n_sorteios):
        sorteio = sortear_dezenas(rng)
        bilhetes = gerar_bilhetes_explicitos(rng, bilhetes_por_sorteio)
        acertos = contar_acertos_explicitos(bilhetes, sorteio)

        valores, contagens = np.unique(bilhetes, return_counts=True)
        freq_todos[valores - NUM_MIN] += contagens

        premiados_mask = acertos >= QUADRA
        if premiados_mask.any():
            bilhetes_premiados = bilhetes[premiados_mask]
            valores_p, contagens_p = np.unique(bilhetes_premiados, return_counts=True)
            freq_premiados[valores_p - NUM_MIN] += contagens_p

            total_sena += int(np.sum(acertos == 6))
            total_quina += int(np.sum(acertos == 5))
            total_quadra += int(np.sum(acertos == 4))

            if len(amostra_exemplos) < 200:
                for b, a in zip(bilhetes_premiados[:5], acertos[premiados_mask][:5]):
                    amostra_exemplos.append({
                        "sorteio_idx": i,
                        "dezenas_sorteadas": sorteio.tolist(),
                        "bilhete": b.tolist(),
                        "acertos": int(a),
                    })

    teste = teste_padrao_premiados(freq_premiados, freq_todos)

    return {
        "n_sorteios": n_sorteios,
        "bilhetes_por_sorteio": bilhetes_por_sorteio,
        "total_bilhetes": n_sorteios * bilhetes_por_sorteio,
        "total_sena": total_sena,
        "total_quina": total_quina,
        "total_quadra": total_quadra,
        "freq_dezenas_premiados": freq_premiados.tolist(),
        "freq_dezenas_todos": freq_todos.tolist(),
        "teste_padrao": teste,
        "amostra_exemplos": amostra_exemplos,
    }
