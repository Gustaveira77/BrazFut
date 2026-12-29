from times import times

tabela_simulada = {}
resultados_simulados = {}

for time in times:

    tabela_simulada[time] = {
        "pontos": 0,
        "jogos": 0,
        "vitorias": 0,
        "empates": 0,
        "derrotas": 0,
        "gols_pro": 0,
        "gols_contra": 0,
        "saldo": 0
    }

