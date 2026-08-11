from times import times

tabela = {}

resultados = {}

for time in times:

    tabela[time] = {
        "pontos": 0,
        "jogos": 0,
        "vitorias": 0,
        "empates": 0,
        "derrotas": 0,
        "gols_pro": 0,
        "gols_contra": 0,
        "saldo": 0
    }

