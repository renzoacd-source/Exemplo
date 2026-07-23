# Exemplo — Estudo estatístico da Mega-Sena

Simulador e estudo estatístico sobre a Mega-Sena: sorteios simulados de
verdade (RNG uniforme, sem reposição, 6 dezenas de 1 a 60), bilhetes
comprados a cada sorteio, estatísticas de premiação, teste de uniformidade
das dezenas, um sub-estudo dedicado a responder "dá pra aprender algo com
quem ganhou?" e geração de jogos finais (aleatórios + sistemas de
fechamento).

## Aviso importante

Sorteios da Mega-Sena são eventos **independentes** e **uniformemente
aleatórios**: toda combinação de 6 dezenas entre as C(60,6) = 50.063.860
possíveis tem exatamente a mesma probabilidade, sempre — e resultados
passados (reais ou simulados) não mudam a probabilidade do próximo
sorteio. Isso é o que a Lei dos Grandes Números realmente diz: frequências
observadas convergem para a distribuição uniforme no longo prazo, então
"dezenas quentes/frias" não existem como sinal, só como ruído estatístico
esperado. Teoria das cordas (física de partículas fundamentais) não tem
qualquer relação com sorteios de loteria.

Este projeto não prevê e não pode prever resultados de loteria. Ele existe
para demonstrar, com rigor estatístico, exatamente esse fato, e para
explorar a matemática que **de fato** se aplica a loterias: testes de
uniformidade, distribuição hipergeométrica de acertos, e sistemas de
fechamento (cobertura combinatória) — ferramentas de gestão de risco entre
várias apostas, não de aumento de probabilidade por bilhete.

## Metodologia

- **Sorteios**: cada sorteio gera 6 dezenas distintas de 1 a 60 via
  `numpy.random.Generator.choice` sem reposição (equivalente a uma
  extração física de bolas numeradas).
- **Crescimento de bilhetes**: começa em 10 bilhetes e dobra a cada
  sorteio até um teto configurável (padrão 100.000/sorteio) — sem teto,
  10 × 2ⁿ ultrapassaria o número de átomos do universo observável (~10⁸⁰)
  bem antes do sorteio 10.000, tornando a simulação literalmente
  impossível de executar.
- **Contagem de acertos em escala**: com até ~1 bilhão de bilhetes no
  estudo completo, gerar e comparar cada bilhete explicitamente seria
  proibitivo. Usamos a distribuição Hipergeométrica(N=60, K=6, n=6), que
  descreve *exatamente* (não por aproximação) o número de acertos de um
  bilhete uniformemente aleatório contra o sorteio — matematicamente
  idêntico a gerar cada bilhete e comparar, só que eficiente. A
  equivalência é verificada em `tests/`.
- **Sub-estudo de padrões**: para investigar se bilhetes premiados têm
  algum padrão, uma amostra menor de sorteios usa bilhetes **explícitos**
  (números reais, não só contagens), permitindo comparar a distribuição de
  dezenas nos bilhetes premiados vs. todos os bilhetes gerados, com teste
  qui-quadrado e tamanho de efeito (Cramér's V) — importante porque, com
  amostras grandes, significância estatística (p < 0,05) não implica
  padrão relevante; ver `RELATORIO.md`.
- **Fechamento (wheeling)**: cobertura combinatória gulosa que garante um
  número mínimo de acertos *se* um número suficiente das dezenas
  sorteadas estiver dentro de um pool escolhido — não altera a
  probabilidade de acertar a sena.

## Estrutura

```
mega_sena/
  draw.py       sorteio oficial (a "roleta")
  tickets.py    cronograma de crescimento de bilhetes (dobra até teto)
  prizes.py     contagem de acertos (atalho hipergeométrico + geração explícita)
  analysis.py   frequência, teste de uniformidade, comparação empírico/teórico
  padroes.py    sub-estudo: há padrão aprendível nos bilhetes premiados?
  wheeling.py   sistemas de fechamento (cobertura combinatória)
run_simulation.py   orquestra o estudo completo e salva resultados em results/
tests/               testes de equivalência estatística
```

## Como rodar

```bash
pip install -r requirements.txt
python3 -m pytest tests/ -q          # testes de equivalência estatística
python3 run_simulation.py            # estudo completo (10.000 sorteios)
```

Parâmetros disponíveis (`python3 run_simulation.py --help`):
`--n-sorteios`, `--inicial`, `--teto`, `--seed`, `--sub-estudo-sorteios`,
`--sub-estudo-bilhetes`, `--out-dir`.

Resultados são salvos em `results/` (CSVs + `resumo.json`). Ver
`RELATORIO.md` para a análise dos resultados do estudo de referência.
