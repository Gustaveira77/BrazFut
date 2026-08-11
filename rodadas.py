from times import times


def gerar_turno(times):

    tabela = times[:]

    rodadas = []

    total_times = len(tabela)


    for rodada in range(total_times - 1):

        jogos = []


        for i in range(total_times // 2):

            casa = tabela[i]
            fora = tabela[total_times - 1 - i]

            jogos.append({
                "casa": casa,
                "fora": fora
            })


        rodadas.append(jogos)


        tabela = (
            [tabela[0]] +
            [tabela[-1]] +
            tabela[1:-1]
        )


    return rodadas



def gerar_rodadas(times):

    turno = gerar_turno(times)


    return turno + [
        [
            {
                "casa": jogo["fora"],
                "fora": jogo["casa"]
            }
            for jogo in rodada
        ]
        for rodada in turno
    ]



rodadas = gerar_rodadas(times)