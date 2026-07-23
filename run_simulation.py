#!/usr/bin/env python3
"""Estudo estatístico da Mega-Sena: simula sorteios reais e bilhetes
comprados, com o volume de bilhetes dobrando a cada sorteio até um teto,
por `--n-sorteios` sorteios. Ao final, produz estatísticas de frequência,
premiação, um sub-estudo sobre se há padrão aprendível nos bilhetes
premiados, exemplos de sistemas de fechamento e jogos finais sugeridos.

IMPORTANTE: nada aqui aumenta a chance de acertar a sena. Sorteios são
independentes e uniformemente aleatórios — este script demonstra isso com
rigor estatístico, não o contrário. Ver README.md e RELATORIO.md.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from mega_sena.analysis import comparar_empirico_teorico, frequencia_dezenas, teste_uniformidade
from mega_sena.draw import sortear_dezenas
from mega_sena.padroes import estudo_padrao_premiados
from mega_sena.prizes import contar_premios, simular_acertos
from mega_sena.tickets import sorteio_do_teto, tickets_no_sorteio
from mega_sena.wheeling import gerar_fechamento


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n-sorteios", type=int, default=10_000)
    p.add_argument("--inicial", type=int, default=10, help="bilhetes no primeiro sorteio")
    p.add_argument("--teto", type=int, default=100_000, help="teto de bilhetes por sorteio")
    p.add_argument("--seed", type=int, default=None, help="semente do RNG (padrão: aleatória)")
    p.add_argument("--sub-estudo-sorteios", type=int, default=150)
    p.add_argument("--sub-estudo-bilhetes", type=int, default=3000)
    p.add_argument("--out-dir", type=str, default="results")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    seed = args.seed if args.seed is not None else int(np.random.SeedSequence().entropy % (2**32))
    rng = np.random.default_rng(seed)

    inicio_teto = sorteio_do_teto(args.inicial, args.teto)
    print(f"[config] seed={seed} n_sorteios={args.n_sorteios} inicial={args.inicial} "
          f"teto={args.teto} (teto atingido no sorteio #{inicio_teto + 1})")

    t0 = time.time()

    sorteios = np.empty((args.n_sorteios, 6), dtype=np.int64)
    linhas_resumo = []
    total_tickets = total_sena = total_quina = total_quadra = 0
    marcos_sena = []

    for i in range(args.n_sorteios):
        dezenas = sortear_dezenas(rng)
        sorteios[i] = dezenas

        n_tickets = tickets_no_sorteio(i, args.inicial, args.teto)
        acertos = simular_acertos(rng, n_tickets)
        premios = contar_premios(acertos)

        total_tickets += n_tickets
        total_sena += premios["sena"]
        total_quina += premios["quina"]
        total_quadra += premios["quadra"]

        if premios["sena"] > 0:
            marcos_sena.append({
                "sorteio_idx": i,
                "dezenas": dezenas.tolist(),
                "n_bilhetes_premiados_sena": premios["sena"],
                "n_tickets_no_sorteio": n_tickets,
            })

        linhas_resumo.append({
            "sorteio": i + 1,
            **{f"d{j+1}": int(dezenas[j]) for j in range(6)},
            "n_tickets": n_tickets,
            "sena": premios["sena"],
            "quina": premios["quina"],
            "quadra": premios["quadra"],
        })

        if (i + 1) % 1000 == 0:
            print(f"[progresso] {i + 1}/{args.n_sorteios} sorteios | "
                  f"{total_tickets:,} bilhetes simulados até agora | "
                  f"{time.time() - t0:.1f}s")

    tempo_simulacao = time.time() - t0
    print(f"[ok] simulação principal concluída em {tempo_simulacao:.1f}s "
          f"({total_tickets:,} bilhetes ao todo)")

    # --- Análises sobre o estudo principal -----------------------------
    freq = frequencia_dezenas(sorteios)
    uniformidade = teste_uniformidade(freq)
    comparacao = comparar_empirico_teorico(total_tickets, total_sena, total_quina, total_quadra)

    # --- Sub-estudo: dá pra aprender algo com quem ganhou? -------------
    print(f"[sub-estudo] gerando {args.sub_estudo_sorteios} sorteios x "
          f"{args.sub_estudo_bilhetes} bilhetes explícitos (números reais)...")
    t1 = time.time()
    padrao = estudo_padrao_premiados(rng, args.sub_estudo_sorteios, args.sub_estudo_bilhetes)
    print(f"[ok] sub-estudo concluído em {time.time() - t1:.1f}s "
          f"({padrao['total_quadra']} quadras, {padrao['total_quina']} quinas, "
          f"{padrao['total_sena']} senas na amostra)")

    # --- Sistemas de fechamento (exemplos) ------------------------------
    pool10 = rng.choice(np.arange(1, 61), size=10, replace=False).tolist()
    fechamento_quadra = gerar_fechamento(sorted(pool10), garantia=4)

    pool8 = rng.choice(np.arange(1, 61), size=8, replace=False).tolist()
    fechamento_quina = gerar_fechamento(sorted(pool8), garantia=5)

    # --- Jogos finais sugeridos ------------------------------------------
    jogos_aleatorios = [sortear_dezenas(rng).tolist() for _ in range(6)]

    # --- Persistência ------------------------------------------------------
    pd.DataFrame(linhas_resumo).to_csv(out_dir / "sorteios.csv", index=False)

    prob_teorica_uniforme = args.n_sorteios * 6 / 60
    pd.DataFrame({
        "dezena": np.arange(1, 61),
        "frequencia_observada": freq,
        "frequencia_esperada_uniforme": prob_teorica_uniforme,
    }).to_csv(out_dir / "frequencia_dezenas.csv", index=False)

    pd.DataFrame(fechamento_quadra["bilhetes"], columns=[f"d{i+1}" for i in range(6)]).to_csv(
        out_dir / "fechamento_pool10_garantia4.csv", index=False)
    pd.DataFrame(fechamento_quina["bilhetes"], columns=[f"d{i+1}" for i in range(6)]).to_csv(
        out_dir / "fechamento_pool8_garantia5.csv", index=False)

    if padrao["amostra_exemplos"]:
        pd.DataFrame(padrao["amostra_exemplos"]).to_csv(out_dir / "sub_estudo_amostra_premiados.csv", index=False)

    resumo = {
        "config": {
            "seed": seed,
            "n_sorteios": args.n_sorteios,
            "inicial": args.inicial,
            "teto": args.teto,
            "sorteio_onde_atinge_teto": inicio_teto + 1,
            "tempo_simulacao_s": tempo_simulacao,
        },
        "totais": {
            "total_tickets": total_tickets,
            "total_sena": total_sena,
            "total_quina": total_quina,
            "total_quadra": total_quadra,
            "n_sorteios_com_sena": len(marcos_sena),
        },
        "uniformidade_dezenas": uniformidade,
        "comparacao_empirico_teorico": comparacao,
        "sub_estudo_padrao_premiados": {k: v for k, v in padrao.items() if k != "amostra_exemplos"},
        "fechamento_exemplo_garantia_quadra": {k: v for k, v in fechamento_quadra.items() if k != "bilhetes"},
        "fechamento_exemplo_garantia_quina": {k: v for k, v in fechamento_quina.items() if k != "bilhetes"},
        "jogos_finais_aleatorios": jogos_aleatorios,
        "marcos_sena": marcos_sena,
    }
    with open(out_dir / "resumo.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, ensure_ascii=False, indent=2)

    print(f"[ok] resultados salvos em {out_dir}/")
    print(json.dumps({k: v for k, v in resumo["totais"].items()}, indent=2, ensure_ascii=False))
    print(f"[ok] tempo total: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
