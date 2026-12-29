from flask import Flask, render_template, request, jsonify
from copy import deepcopy

import os
from times import times
from escudos import escudos
from campeonato import tabela_simulada, resultados_simulados
from rodadas import rodadas
from datetime import datetime, timezone, timedelta
import unicodedata
from api.api_futebol import (
    buscar_rodada,
    buscar_classificacao,
    buscar_rodada_atual,
    buscar_artilharia,
    buscar_foto_jogador
)


app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print(
    "MENDOZA:",
    os.path.exists(
        os.path.join(BASE_DIR, "static", "img", "jogadores", "mendoza.jpeg")
    )
)

print(
    "BARREAL:",
    os.path.exists(
        os.path.join(BASE_DIR, "static", "img", "jogadores", "barreal.jpeg")
    )
)


rodada_atual = buscar_rodada_atual()
MAPA_NOMES_API = {
    "CA Paranaense": "Athletico-PR",
    "CA Mineiro": "Atlético-MG",
    "SC Internacional": "Internacional",
    "SE Palmeiras": "Palmeiras",
    "CR Flamengo": "Flamengo",
    "Botafogo FR": "Botafogo",
    "EC Bahia": "Bahia",
    "Fluminense FC": "Fluminense",
    "Grêmio FBPA": "Grêmio",


"SC Corinthians Paulista": "Corinthians",
    "Cruzeiro EC": "Cruzeiro",
    "São Paulo FC": "São Paulo",
    "CR Vasco da Gama": "Vasco",
    "EC Vitória": "Vitória",
    "Santos FC": "Santos",
    "Coritiba FBC": "Coritiba",
    "RB Bragantino": "Bragantino",
    "Mirassol FC": "Mirassol",
"Chapecoense AF": "Chapecoense",
    "Clube do Remo": "Remo"
}
ESTADIOS = {
    "Athletico-PR": "Ligga Arena",
    "Atlético-MG": "Arena MRV",
    "Bahia": "Casa de Apostas Arena Fonte Nova",
    "Botafogo": "Estádio Nilton Santos",
    "Bragantino": "Estádio Municipal Cícero de Souza Marques",
    "Chapecoense": "Arena Condá",
    "Corinthians": "Neo Química Arena",
    "Coritiba": "Couto Pereira",
    "Cruzeiro": "Mineirão",
    "Flamengo": "Maracanã",
    "Fluminense": "Maracanã",
    "Grêmio": "Arena do Grêmio",
    "Internacional": "Beira-Rio",
    "Mirassol": "Estádio José Maria de Campos Maia",
    "Palmeiras": "Allianz Parque",
    "Remo": "Estádio Olímpico do Pará",
    "Santos": "Vila Belmiro",
    "São Paulo": "MorumBIS",
    "Vasco": "São Januário",
    "Vitória": "Barradão"
}

def pegar_jogos():
    """
    Busca os jogos reais da rodada atual na API.
    Prepara os dados que serão exibidos nos cards.
    """

    rodada = rodada_atual

    dados = buscar_rodada(rodada)

    jogos_api = []

    for jogo in dados["matches"]:

        # ==============================
        # NOMES DOS TIMES
        # ==============================

        nome_api_casa = jogo["homeTeam"]["name"]
        nome_api_fora = jogo["awayTeam"]["name"]

        casa = MAPA_NOMES_API.get(
            nome_api_casa,
            nome_api_casa
        )

        fora = MAPA_NOMES_API.get(
            nome_api_fora,
            nome_api_fora
        )


        # ==============================
        # PLACAR
        # ==============================

        gols_casa = jogo["score"]["fullTime"]["home"]
        gols_fora = jogo["score"]["fullTime"]["away"]


        # ==============================
        # DATA E HORA
        # ==============================

        data_jogo = datetime.fromisoformat(
            jogo["utcDate"].replace("Z", "+00:00")
        )

        # Converte UTC para horário de Brasília
        data_jogo = data_jogo.astimezone(
            timezone(timedelta(hours=-3))
        )
        data_formatada = data_jogo.strftime("%d/%m/%Y")
        hora_formatada = data_jogo.strftime("%H:%M")


        # ==============================
        # ESTÁDIO
        # ==============================

        estadio = jogo.get("venue")

        if not estadio:
            estadio = ESTADIOS.get(casa)

        # ==============================
        # STATUS
        # ==============================

        status = jogo.get("status")

        minuto = jogo.get("minute")


        # ==============================
        # MONTA O JOGO
        # ==============================

        jogos_api.append({

            "casa": casa,
            "fora": fora,

            "data": data_formatada,
            "horario": hora_formatada,

            "estadio": estadio,

            "status": status,
            "minuto": minuto,

            "golsCasa": gols_casa,
            "golsFora": gols_fora
        })


    return jogos_api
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


def pegar_classificacao_real():
    """
    Busca a classificação REAL do Brasileirão na API.
    """

    dados = buscar_classificacao()

    classificacao = []

    for tabela_api in dados["standings"]:

        if tabela_api["type"] != "TOTAL":
            continue

        for posicao in tabela_api["table"]:

            nome_api = posicao["team"]["name"]

            nome_brazfut = MAPA_NOMES_API.get(
                nome_api,
                nome_api
            )

            classificacao.append(
                (
                    nome_brazfut,
                    {
                        "posicao": posicao["position"],
                        "jogos": posicao["playedGames"],
                        "vitorias": posicao["won"],
                        "empates": posicao["draw"],
                        "derrotas": posicao["lost"],
                        "gols_pro": posicao["goalsFor"],
                        "gols_contra": posicao["goalsAgainst"],
                        "saldo": posicao["goalDifference"],
                        "pontos": posicao["points"]
                    }
                )
            )
    for time, dados_time in classificacao:
        print(time, "-> posição:", dados_time["posicao"])

    ordem_final = [
        "Flamengo",
        "Palmeiras",
        "Cruzeiro",
        "Fluminense",
        "Bahia",
        "Athletico-PR",
        "Santos",
        "Bragantino",
        "Vasco",
        "Atlético-MG",
        "São Paulo",
        "Corinthians",
        "Coritiba",
        "Vitória",
        "Mirassol",
        "Grêmio",
        "Botafogo",
        "Internacional",
        "Remo",
        "Chapecoense"
    ]

    classificacao.sort(
        key=lambda item: ordem_final.index(item[0])
    )

    return classificacao


FOTOS_LOCAIS = {
        ("Kevin Serna", "Fluminense"): "kevin_serna.jpeg",
        ("Kevin Viveros", "Athletico-PR"): "kevin_viveros.jpeg",
        ("Viveros", "Athletico-PR"): "kevin_viveros.jpeg",
        ("Pedro", "Flamengo"): "pedro.jpeg",
        ("Danilo dos Santos de Oliveira", "Botafogo"): "danilo.jpeg",
        ("John Kennedy", "Fluminense"): "john_kennedy.jpeg",
        ("Matheus Pereira", "Cruzeiro"): "matheus_pereira.jpeg",
        ("Samuel Lino", "Flamengo"): "samuel_lino.jpeg",
        ("Carlos Renê", "Vitória"): "carlos_rene.jpeg",
    ("Mauricio", "Palmeiras"): "mauricio.jpeg",
    ("Luciano", "São Paulo"): "luciano.jpeg",
    ("Breno Lopes", "Coritiba"): "breno_lopes.jpeg",
    ("Neymar", "Santos"): "neymar.jpeg",
    ("Pedro Rocha", "Coritiba"): "pedro_rocha.jpeg",
    ("Carlos Eduardo", "Mirassol"): "carlos_eduardo.jpeg",
    ("Arthur Cabral", "Botafogo"): "arthur_cabral.jpeg",
    ("Hulk", "Fluminense"): "hulk.jpeg",
    ("Carbonero", "Internacional"): "carbonero.jpeg",
    ("Lucas Barbosa", "Bragantino"): "lucas_barbosa.jpeg",
    ("Lucas Paquetá", "Flamengo"): "lucas_paqueta.jpeg",
    ("Matheuzinho", "Vitória"): "matheuzinho.jpeg",
    ("Carrascal", "Flamengo"): "carrascal.jpeg",
    ("Isidro Pitta", "Bragantino"): "isidro_pitta.jpeg",
    ("Jaja Silva", "Remo"): "jaja_silva.jpeg",
    ("Savarino", "Fluminense"): "savarino.jpeg",
    ("Vitor Roque", "Palmeiras"): "vitor_roque.jpeg",
    ("Stiven Mendoza", "Athletico-PR"): "mendoza.jpeg",
    ("Álvaro Barreal", "Santos"): "barreal.jpeg",
    ("Luciano Acosta", "Fluminense"): "luciano_acosta.jpeg",
    ("Renato Kayzer", "Vitória"): "renato_kayzer.jpeg",
    ("Alef Manga", "Remo"): "alef_manga.jpeg",
    ("Joaquín Lavega", "Coritiba"): "joaquin_lavega.jpg",
    ("Bidu", "Corinthians"): "bidu.jpeg",
    ("Tomás Cuello", "Atlético-MG"): "tomas_cuello.jpeg",
    ("Erick", "Vitória"): "erick.jpeg",
    ("Christian", "Cruzeiro"): "christian.jpeg",
    ("Bernard", "Atlético-MG"): "bernard.jpeg",
    ("Alexandro Bernabei", "Internacional"): "Alexandro_bernabei.jpeg",
    ("Carlos Gómez", "Vasco"): "carlos_gomez.jpeg",
    ("Marcinho", "Chapecoense"): "marcinho.jpeg",
    ("Leozinho", "Athletico-PR"): "leozinho.jpeg",
    ("Victor Hugo", "Atlético-MG"): "victor_hugo.jpeg",
    ("Jean Lucas", "Bahia"): "jean_lucas.jpeg",
    ("Gonzalo Plata", "Flamengo"): "gonzalo_plata.jpeg",
    ("Matheus Martins", "Botafogo"): "matheus_martins.jpeg",
    ("Artur Guimarães", "São Paulo"): "artur_guimaraes.jpeg",
    ("Giorgian de Arrascaeta", "Flamengo"): "arrascaeta.jpeg",
    ("Igor Formiga", "Mirassol"): "igor_formiga.jpeg",
    ("Gustavo Gómez", "Palmeiras"): "gustavo_gomez.jpeg",
    ("Vitor Bueno", "Remo"): "vitor_bueno.jpg",
    ("Luiz Gustavo", "Athletico-PR"): "luiz_gustavo.webp",
    ("Allan", "Palmeiras"): "allan.jpeg",
    ("Erick", "Bahia"): "erick.webp",
    ("Alex Telles", "Botafogo"): "alex_telles.jpeg",
    ("Gabriel Taliari", "Remo"): "gabriel_taliari.jpeg",
    ("David", "Vasco"): "david.jpeg",
    ("Everaldo", "Bahia"): "everaldo.jpeg",
    ("Yuri Alberto", "Corinthians"): "yuri_alberto.jpeg",
    ("Alerrandro", "Internacional"): "alerrandro.jpeg",
    ("Reinier", "Atlético-MG"): "reinier.jpeg",
    ("André Luiz", "Corinthians"): "andre_luiz.jpeg",
    ("Ferreira", "São Paulo"): "ferreira.jpeg",
    ("Tiago", "Coritiba"): "tiago.jpeg",
    ("Jorginho", "Flamengo"): "jorginho.jpeg",
    ("Benjamín Rollheiser", "Santos"): "benrna.jpeg",
    ("Keny Arroyo", "Cruzeiro"): "keny_arroyo.jpeg",
    ("Vitinho", "Internacional"): "vitinho.jpeg",
    ("Alejo Véliz", "Bahia"): "alejo_veliz.jpeg",
    ("Gustavo Henrique", "Corinthians"): "gustavo_henrique.jpeg",
    ("Colidio", "Vasco"): "colidio.jpeg",
    ("Erick", "Bahia"): "erick_atacante.jpeg",
    ("Bruno Duarte", "Vasco"): "bruno_duarte.jpeg",
    ("gabriel barbosa", "santos"): "gabriel_barbosa.jpeg",
    ("Gabriel", "Santos"): "gabriel_barbosa.jpeg",
    ("jefferson savarino", "fluminense"): "jefferson_savarino.jpeg",
    ("alan patrick", "internacional"): "alan_patrick.jpeg",
    ("agustin canobbio", "fluminense"): "agustin_canobbio.jpeg",
    ("thiago mendes", "vasco"): "thiago_mendes.jpeg",
    ("hercules", "fluminense"): "hercules.jpeg",
    ("rodrigo castillo", "fluminense"): "rodrigo_castillo.jpeg",
    ("ramon sosa", "palmeiras"): "ramon_sosa.jpeg",
    ("kerwin vargas", "athletico-pr"): "kerwin_vargas.jpeg",
    ("alan lescano", "vasco"): "alan_lescano.jpeg",
    ("victor hugo gomes", "atletico mineiro"): "victor_hugo_gomes.jpeg",
    ("isidro pitta", "bragantino"): "isidro_pitta.jpeg",
    ("Renê", "Vitória"): "carlos_rene.jpeg",
    ("Calleri", "São Paulo"): "calleri.jpeg",
    ("Flaco López", "Palmeiras"): "flaco_lopez.jpeg",
    ("Danilo", "Botafogo"): "danilo.jpeg",
    ("Jajá", "Remo"): "jaja_silva.jpeg",
    ("Kaio César", "Corinthians"): "kaio_cesar.jpeg",
    ("Eduardo", "Mirassol"): "carlos_eduardo.jpeg",
    ("Mendoza", "Athletico-PR"): "mendoza.jpeg",
    ("Arias", "Palmeiras"): "arias.jpeg",
    ("Savarino", "Fluminense"): "savarino.jpeg",
    ("Lucho Acosta", "Fluminense"): "luciano_acosta.jpeg",
    ("Edenílson", "Botafogo"): "edenilson.jpeg",
    ("Matheus Bidu", "Corinthians"): "bidu.jpeg",
    ("Canobbio", "Fluminense"): "agustin_canobbio.jpeg",
    ("Cuello", "Atlético-MG"): "tomas_cuello.jpeg",
    ("Lavega", "Coritiba"): "joaquin_lavega.jpg",
    ("Luciano Juba", "Bahia"): "luciano_juba.png",
    ("Flaco Lopez", "Palmeiras"): "flaco_lopez.jpg",
    ("Kaio César", "Corinthians"): "kaio_cesar.jpg",
    ("Arias", "Palmeiras"): "arias.jpeg",
    ("Savarino", "Fluminense"): "jefferson_savarino.jpeg",
}

def normalizar_texto(texto):
    texto = texto.strip().casefold()
    texto = unicodedata.normalize("NFD", texto)

    return "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )


def buscar_foto_local(nome_jogador, nome_time):
    nome_jogador = normalizar_texto(nome_jogador)
    nome_time = normalizar_texto(nome_time)

    for (jogador, time), nome_arquivo in FOTOS_LOCAIS.items():
        jogador = normalizar_texto(jogador)
        time = normalizar_texto(time)

        if jogador == nome_jogador and time == nome_time:
            caminho_fisico = os.path.join(
                BASE_DIR,
                "static",
                "img",
                "jogadores",
                nome_arquivo
            )
            print("ARQUIVO BARREAL:", repr(nome_arquivo))
            print("CAMINHO BARREAL:", caminho_fisico)
            print("ARQUIVO EXISTE:", os.path.exists(caminho_fisico))

            if os.path.exists(caminho_fisico):
                return f"/static/img/jogadores/{nome_arquivo}"

            return None

ARTILHARIA_GE = [
    {"nome": "Viveros", "time": "Athletico-PR", "gols": 21, "funcao": "Atacante"},
    {"nome": "Pedro", "time": "Flamengo", "gols": 21, "funcao": "Atacante"},

    {"nome": "Kaio Jorge", "time": "Cruzeiro", "gols": 16, "funcao": "Atacante"},
    {"nome": "Gabriel", "time": "Santos", "gols": 16, "funcao": "Atacante"},

    {"nome": "Samuel Lino", "time": "Flamengo", "gols": 14, "funcao": "Atacante"},

    {"nome": "Renê", "time": "Vitória", "gols": 13, "funcao": "Atacante"},

    {"nome": "Calleri", "time": "São Paulo", "gols": 12, "funcao": "Atacante"},

    {"nome": "Carlos Vinícius", "time": "Grêmio", "gols": 11, "funcao": "Atacante"},
    {"nome": "Matheus Pereira", "time": "Cruzeiro", "gols": 11, "funcao": "Meio-campo"},
    {"nome": "Luciano Juba", "time": "Bahia", "gols": 11, "funcao": "Lateral-esquerdo"},

    {"nome": "Flaco López", "time": "Palmeiras", "gols": 10, "funcao": "Atacante"},
    {"nome": "Danilo", "time": "Botafogo", "gols": 10, "funcao": "Volante"},
    {"nome": "Maurício", "time": "Palmeiras", "gols": 10, "funcao": "Meio-campo"},
    {"nome": "Breno Lopes", "time": "Coritiba", "gols": 10, "funcao": "Atacante"},
    {"nome": "Neymar", "time": "Santos", "gols": 10, "funcao": "Meio-campo"},
    {"nome": "Jajá", "time": "Remo", "gols": 10, "funcao": "Atacante"},

    {"nome": "Luciano", "time": "São Paulo", "gols": 9, "funcao": "Atacante"},
    {"nome": "John Kennedy", "time": "Fluminense", "gols": 9, "funcao": "Atacante"},
    {"nome": "Pedro Rocha", "time": "Coritiba", "gols": 9, "funcao": "Atacante"},
    {"nome": "Kaio César", "time": "Corinthians", "gols": 9, "funcao": "Atacante"},

    {"nome": "Eduardo", "time": "Mirassol", "gols": 8, "funcao": "Meio-campo"},
    {"nome": "Carbonero", "time": "Internacional", "gols": 8, "funcao": "Atacante"},
    {"nome": "Lucas Barbosa", "time": "Bragantino", "gols": 8, "funcao": "Atacante"},
    {"nome": "Carrascal", "time": "Flamengo", "gols": 8, "funcao": "Meio-campo"},

    {"nome": "Mendoza", "time": "Athletico-PR", "gols": 7, "funcao": "Atacante"},
    {"nome": "Arthur Cabral", "time": "Botafogo", "gols": 7, "funcao": "Atacante"},
    {"nome": "Hulk", "time": "Fluminense", "gols": 7, "funcao": "Atacante"},
    {"nome": "Thiago Mendes", "time": "Vasco", "gols": 7, "funcao": "Volante"},
    {"nome": "Arias", "time": "Palmeiras", "gols": 7, "funcao": "Meio-campo"},
    {"nome": "Lucas Paquetá", "time": "Flamengo", "gols": 7, "funcao": "Meio-campo"},
    {"nome": "Savarino", "time": "Fluminense", "gols": 7, "funcao": "Meio-campo"},

    {"nome": "Renato Kayzer", "time": "Vitória", "gols": 6, "funcao": "Atacante"},
    {"nome": "Lucho Acosta", "time": "Fluminense", "gols": 6, "funcao": "Meio-campo"},
    {"nome": "Edenílson", "time": "Botafogo", "gols": 6, "funcao": "Volante"},
    {"nome": "Matheus Bidu", "time": "Corinthians", "gols": 6, "funcao": "Lateral-esquerdo"},
    {"nome": "Alan Patrick", "time": "Internacional", "gols": 6, "funcao": "Meio-campo"},
    {"nome": "Canobbio", "time": "Fluminense", "gols": 6, "funcao": "Atacante"},
    {"nome": "Hércules", "time": "Fluminense", "gols": 6, "funcao": "Volante"},
    {"nome": "Rodrigo Castillo", "time": "Fluminense", "gols": 6, "funcao": "Atacante"},
    {"nome": "Yuri Alberto", "time": "Corinthians", "gols": 6, "funcao": "Atacante"},
    {"nome": "Cuello", "time": "Atlético-MG", "gols": 6, "funcao": "Atacante"},
    {"nome": "Alerrandro", "time": "Internacional", "gols": 6, "funcao": "Atacante"},
    {"nome": "Leozinho", "time": "Athletico-PR", "gols": 6, "funcao": "Atacante"},

    {"nome": "Vitor Roque", "time": "Palmeiras", "gols": 5, "funcao": "Atacante"},
    {"nome": "Alef Manga", "time": "Remo", "gols": 5, "funcao": "Atacante"},
    {"nome": "Ramón Sosa", "time": "Palmeiras", "gols": 5, "funcao": "Atacante"},
    {"nome": "Lavega", "time": "Coritiba", "gols": 5, "funcao": "Atacante"},
    {"nome": "Matheuzinho", "time": "Vitória", "gols": 5, "funcao": "Meio-campo"},
    {"nome": "Erick", "time": "Vitória", "gols": 5, "funcao": "Atacante"},
    {"nome": "Christian", "time": "Cruzeiro", "gols": 5, "funcao": "Meio-campo"},
]


def pegar_artilharia():
    """
    Prepara a artilharia usando o ranking oficial do GE.
    """

    artilharia = []

    for jogador in ARTILHARIA_GE:
        nome_jogador = jogador["nome"]
        nome_time = jogador["time"]
        gols = jogador["gols"]
        funcao = jogador["funcao"]

        # Primeiro tenta encontrar a foto na pasta local
        foto = buscar_foto_local(nome_jogador, nome_time)

        # Se não encontrar, tenta buscar uma foto alternativa
        if not foto:
            foto = buscar_foto_jogador(nome_jogador, nome_time)

        artilharia.append({
            "nome": nome_jogador,
            "time": nome_time,
            "gols": gols,
            "funcao": funcao,
            "foto": foto
        })

    # Define a posição do ranking, respeitando os empates
    posicao = 0
    gols_anterior = None

    for jogador in artilharia:
        if jogador["gols"] != gols_anterior:
            posicao += 1
            jogador["posicao"] = posicao
        else:
            jogador["posicao"] = None

        gols_anterior = jogador["gols"]

    return artilharia




def criar_tabela_simulada():

    classificacao_real = pegar_classificacao_real()

    tabela = {}

    for time, dados in classificacao_real:

        tabela[time] = deepcopy(dados)

        tabela[time].pop("posicao", None)

    return tabela

def atualizar_tabela(tabela, time1, time2, gols1, gols2):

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



def recalcular_tabela_simulada():

    tabela = criar_tabela_simulada()

    for (rodada, timeCasa, timeFora), (golsCasa, golsFora) in resultados_simulados.items():

        atualizar_tabela(
            tabela,
            timeCasa,
            timeFora,
            golsCasa,
            golsFora
        )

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



@app.route("/atualizar", methods=["POST"])
def atualizar():

    dados = request.get_json()

    timeCasa = dados["casa"]
    timeFora = dados["fora"]

    golsCasa = int(dados["golsCasa"])
    golsFora = int(dados["golsFora"])


    print("\n====================================")
    print("⚽ NOVA SIMULAÇÃO")
    print("Jogo:", timeCasa, "x", timeFora)
    print("Placar:", golsCasa, "x", golsFora)


    # ==========================================
    # SALVA OU ATUALIZA O RESULTADO
    # ==========================================

    resultados_simulados[
        (rodada_atual, timeCasa, timeFora)
    ] = (
        golsCasa,
        golsFora
    )


    print("📦 Resultados simulados:")
    print(resultados_simulados)


    # ==========================================
    # RECALCULA
    # ==========================================

    classificacao = recalcular_tabela_simulada()


    print("📊 CLASSIFICAÇÃO CALCULADA:")

    for posicao, (time, dados_time) in enumerate(classificacao, start=1):

        if time in [timeCasa, timeFora]:

            print(
                posicao,
                time,
                "| P:", dados_time["pontos"],
                "| J:", dados_time["jogos"],
                "| V:", dados_time["vitorias"],
                "| E:", dados_time["empates"],
                "| D:", dados_time["derrotas"]
            )


    print("====================================\n")


    return jsonify({
        "sucesso": True,
        "classificacao": classificacao
    })



@app.route("/")
def inicio():

    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao_real(),

        jogos=pegar_jogos(),

        rodada=rodada_atual,

        artilharia=pegar_artilharia()
    )



@app.route("/proxima")
def proxima():

    global rodada_atual

    if rodada_atual < 38:
        rodada_atual += 1


    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao_real(),

        jogos=pegar_jogos(),

        rodada=rodada_atual,

        artilharia=pegar_artilharia()
    )



@app.route("/voltar")
def voltar():

    global rodada_atual

    if rodada_atual > 1:
        rodada_atual -= 1


    return render_template(
        "index.html",

        escudos=escudos,

        classificacao=pegar_classificacao_real(),

        jogos=pegar_jogos(),

        rodada=rodada_atual,

        artilharia=pegar_artilharia()
    )



if __name__ == "__main__":

    app.run(debug=True)