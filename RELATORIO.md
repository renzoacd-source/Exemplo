# Relatório — Estudo Estatístico da Mega-Sena

Estudo de referência gerado por `python3 run_simulation.py` (seed
`2202982245`, reprodutível com `--seed 2202982245`). Dados completos em
`results/`.

## Conclusão em uma frase

**Não existe padrão explorável nos números da Mega-Sena.** Os resultados
abaixo confirmam exatamente o que a teoria da probabilidade prevê para um
sorteio justo — nem mais, nem menos — e é isso que torna o estudo válido:
se tivéssemos encontrado um "padrão", o problema estaria no simulador, não
numa descoberta sobre a loteria.

## 1. O estudo

- **10.000 sorteios** simulados (RNG uniforme, 6 dezenas de 1 a 60, sem
  reposição — o mesmo processo de uma extração física de bolas).
- Bilhetes comprados por sorteio começam em **10** e **dobram a cada
  sorteio até um teto de 100.000/sorteio** (atingido no sorteio nº 15;
  sem esse teto, o crescimento geométrico puro exigiria mais bilhetes que
  átomos no universo observável muito antes do sorteio 10.000).
- **Total: 998.763.830 bilhetes** (quase 1 bilhão) comparados contra os
  10.000 sorteios.
- Tempo de execução: **52 segundos**.

## 2. As dezenas sorteadas são uniformes?

Teste qui-quadrado de aderência sobre a frequência das 60 dezenas ao
longo dos 10.000 sorteios (60.000 dezenas sorteadas no total, ~1.000
ocorrências esperadas por dezena):

| Estatística | Valor |
|---|---|
| χ² | 46,93 |
| graus de liberdade | 59 |
| p-valor | **0,872** |
| Uniforme a 5%? | **Sim** |

Um p-valor alto aqui é o resultado *correto* — não há evidência de que
alguma dezena saia mais que outra. Dados em
`results/frequencia_dezenas.csv`.

## 3. Estatísticas de premiação: empírico vs. teórico

| Categoria | Prob. teórica | Ocorrências observadas | Ocorrências esperadas | Obs/Esperado |
|---|---|---|---|---|
| Sena (6 acertos) | 1 em 50.063.860 | **18** | 19,95 | 0,90 |
| Quina (5 acertos) | 1 em 154.518 | **6.357** | 6.463,7 | 0,98 |
| Quadra (4 acertos) | 1 em 2.332 | **428.079** | 428.222,4 | 1,00 |

As três categorias caem dentro da variação estatística normal em relação
ao valor esperado — de novo, exatamente o que a teoria prevê, sem desvio
sistemático em nenhuma direção. Os 18 bilhetes premiados com a sena estão
listados em `results/resumo.json` (`marcos_sena`), cada um comparado a um
sorteio diferente dentre os 10.000 — nenhum concentrado em sorteios ou
dezenas específicas.

**Nota sobre a Lei dos Grandes Números**: é isso que ela realmente
significa aqui — a *frequência relativa* observada converge para a
probabilidade teórica à medida que o número de tentativas cresce. Ela não
diz (e não pode dizer) nada sobre *qual* será o próximo resultado
individual. Usá-la para "prever" um sorteio específico é um erro conceitual
comum, não uma aplicação válida do teorema.

## 4. Dá para aprender algo com quem foi premiado?

Sub-estudo dedicado, com **bilhetes explícitos** (números reais gerados e
comparados um a um, não só contagem de acertos): 150 sorteios × 3.000
bilhetes = 450.000 bilhetes, resultando em 188 quadras e 2 quinas.
Comparamos a distribuição das dezenas *dentro dos bilhetes premiados*
contra a distribuição das dezenas em *todos* os bilhetes gerados:

| Estatística | Valor |
|---|---|
| χ² | 57,19 |
| p-valor | 0,543 |
| Cramér's V (tamanho do efeito) | **0,0046** |
| Diferença estatisticamente significativa? | Não |
| Efeito desprezível? | **Sim** |

Não há diferença detectável entre "quais dezenas aparecem em bilhetes
premiados" e "quais dezenas aparecem em qualquer bilhete" — porque um
bilhete não tem nada de especial antes de ser comparado ao sorteio; ele só
"vira premiado" depois, por acaso. **Não existe característica dos
bilhetes premiados para se aprender**, e o teste confirma isso tanto na
significância estatística quanto — mais importante — no tamanho do
efeito, que é essencialmente zero.

*(Nota metodológica incluída de propósito: com amostras muito grandes, um
teste qui-quadrado pode acusar "significância" a partir de ruído
irrelevante, simplesmente porque tem muito poder estatístico. Por isso
reportamos Cramér's V ao lado do p-valor — é o tamanho do efeito, não a
significância, que diz se algo é realmente aproveitável.)*

## 5. Sistemas de fechamento (wheeling)

Fechamentos **não aumentam a chance de ganhar a sena** — cada combinação
de 6 dezenas continua tendo exatamente a mesma probabilidade
(1/50.063.860), sempre. O que um fechamento faz é garantir uma cobertura
combinatória: *se* um número suficiente das dezenas sorteadas estiver
dentro do seu pool de dezenas escolhidas, pelo menos um dos seus bilhetes
terá a garantia mínima. Dois exemplos gerados (cobertura verificada por
força bruta em `tests/test_fechamento.py`):

**Garantia de quadra, pool de 10 dezenas** `[4,16,26,29,30,36,37,41,42,59]`:
23 bilhetes (vs. 210 no fechamento completo — 89% de redução), garantindo
que, se pelo menos 4 das 6 dezenas sorteadas estiverem nesse pool, um dos
23 bilhetes acerta pelo menos 4. Lista completa em
`results/fechamento_pool10_garantia4.csv`.

**Garantia de quina, pool de 8 dezenas** `[2,14,19,46,51,53,56,57]`: 12
bilhetes (vs. 28 no fechamento completo — 57% de redução). Lista em
`results/fechamento_pool8_garantia5.csv`.

Custo: cada bilhete do fechamento custa o preço normal de uma aposta
simples — o "desconto" está na cobertura combinatória, não no preço. É uma
ferramenta de gestão de risco entre múltiplas apostas relacionadas, não
uma vantagem probabilística.

## 6. Jogos finais gerados

Seis combinações, geradas pelo mesmo processo aleatório uniforme usado nos
sorteios (não existe combinação "melhor" — toda combinação de 6 dezenas
tem probabilidade idêntica; qualquer sequência de números que você
escolher à mão tem exatamente a mesma chance destas):

```
04-10-12-18-21-57
05-30-35-43-44-60
05-22-26-44-52-59
07-10-11-42-46-57
12-14-16-28-46-49
03-04-07-16-20-47
```

Se preferir jogar com **garantia de cobertura** em vez de bilhetes
independentes, use os jogos do fechamento de quadra (seção 5,
`results/fechamento_pool10_garantia4.csv`) — 23 bilhetes cobrindo o pool
de 10 dezenas escolhido.

## Reprodutibilidade

```bash
python3 -m pytest tests/ -q
python3 run_simulation.py --seed 2202982245
```

Rodar sem `--seed` gera uma nova amostra aleatória a cada execução — os
números específicos mudam, mas os padrões estatísticos acima (uniformidade
confirmada, obs/esperado ≈ 1, efeito desprezível nos premiados) se repetem
sempre, porque são consequência da matemática do sorteio, não desta
execução específica.
