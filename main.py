from flask import Flask, render_template, request, jsonify

from times import times
from escudos import escudos
from campeonato import tabela, resultados
from rodadas import rodadas


app = Flask(__name__)


rodada_atual = 0


def pegar_jogos():
    return rodadas[rodada_atual]


def pegar_classificacao():

    return sorted(
        tabela.items(),
        key=lambda item: (
            item[1]["pontos"],
            item[1]["vitorias"],
            item[1]["saldo"],
            item[1]["gols_pro"]
        ),
        reverse=True
    )


def atualizar_tabela(time1, time2, gols1, gols2):

    # Jogos
    tabela[time1]["jogos"] += 1
    tabela[time2]["jogos"] += 1


    # Gols pró
    tabela[time1]["gols_pro"] += gols1
    tabela[time2]["gols_pro"] += gols2


    # Gols contra
    tabela[time1]["gols_contra"] += gols2
    tabela[time2]["gols_contra"] += gols1


    # Saldo de gols
    tabela[time1]["saldo"] = (
        tabela[time1]["gols_pro"]
        - tabela[time1]["gols_contra"]
    )

    tabela[time2]["saldo"] = (
        tabela[time2]["gols_pro"]
        - tabela[time2]["gols_contra"]
    )


    # Resultado
    if gols1 > gols2:

        tabela[time1]["pontos"] += 3
        tabela[time1]["vitorias"] += 1
        tabela[time2]["derrotas"] += 1


    elif gols2 > gols1:

        tabela[time2]["pontos"] += 3
        tabela[time2]["vitorias"] += 1
        tabela[time1]["derrotas"] += 1


    else:

        tabela[time1]["pontos"] += 1
        tabela[time2]["pontos"] += 1

        tabela[time1]["empates"] += 1
        tabela[time2]["empates"] += 1



def recalcular_tabela():

    # Zera a tabela
    for time in tabela:

        tabela[time]["pontos"] = 0
        tabela[time]["jogos"] = 0
        tabela[time]["vitorias"] = 0
        tabela[time]["empates"] = 0
        tabela[time]["derrotas"] = 0
        tabela[time]["gols_pro"] = 0
        tabela[time]["gols_contra"] = 0
        tabela[time]["saldo"] = 0


    # Recalcula todos os resultados salvos
    for (rodada, timeCasa, timeFora), (golsCasa, golsFora) in resultados.items():

        atualizar_tabela(
            timeCasa,
            timeFora,
            golsCasa,
            golsFora
        )



@app.route("/atualizar", methods=["POST"])
def atualizar():

    dados = request.get_json()


    timeCasa = dados["casa"]
    timeFora = dados["fora"]

    golsCasa = dados["golsCasa"]
    golsFora = dados["golsFora"]


    # Salva ou substitui o resultado daquela partida
    resultados[
        (rodada_atual, timeCasa, timeFora)
    ] = (
        golsCasa,
        golsFora
    )


    # Recalcula toda a classificação
    recalcular_tabela()


    # Pega classificação atualizada
    classificacao = pegar_classificacao()


    return jsonify(classificacao)



@app.route("/")
def inicio():

    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao(),

        jogos=pegar_jogos(),

        rodada=rodada_atual + 1
    )



@app.route("/proxima")
def proxima():

    global rodada_atual


    if rodada_atual < len(rodadas) - 1:

        rodada_atual += 1


    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao(),

        jogos=pegar_jogos(),

        rodada=rodada_atual + 1
    )



@app.route("/voltar")
def voltar():

    global rodada_atual


    if rodada_atual > 0:

        rodada_atual -= 1


    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao(),

        jogos=pegar_jogos(),

        rodada=rodada_atual + 1
    )



if __name__ == "__main__":

    app.run(debug=True)