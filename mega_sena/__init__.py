"""Simulador estatístico da Mega-Sena.

Este pacote NÃO prevê resultados de loteria. Sorteios da Mega-Sena são
eventos independentes e uniformemente aleatórios: cada uma das
C(60,6) = 50.063.860 combinações possíveis tem exatamente a mesma
probabilidade em todo sorteio, e sorteios passados (reais ou simulados)
não alteram essa probabilidade. O que este pacote demonstra, com rigor
estatístico, é exatamente isso — e explora o que a matemática realmente
permite: testes de uniformidade, estatísticas de premiação e sistemas de
fechamento (cobertura combinatória), que gerenciam risco mas não alteram
a chance de acerto por combinação.
"""
