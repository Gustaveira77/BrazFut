
import os
import json
import unicodedata

from urllib.request import Request, urlopen
from urllib.parse import quote
from urllib.error import HTTPError, URLError
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()

BASE_URL = "https://api.football-data.org/v4"


def fazer_requisicao(endpoint):
    """
    Faz uma requisição autenticada para a API football-data.org.
    """
    api_key = os.getenv("FOOTBALL_DATA_API_KEY")

    if not api_key:
        raise RuntimeError(
            "A variável FOOTBALL_DATA_API_KEY não foi encontrada."
        )

    url = f"{BASE_URL}{endpoint}"

    requisicao = Request(
        url,
        headers={
            "X-Auth-Token": api_key
        }
    )

    try:
        with urlopen(requisicao) as resposta:
            dados = resposta.read().decode("utf-8")
            return json.loads(dados)

    except HTTPError as erro:
        raise RuntimeError(
            f"Erro HTTP {erro.code} ao acessar a API."
        ) from erro

    except URLError as erro:
        raise RuntimeError(
            f"Erro de conexão com a API: {erro.reason}"
        ) from erro


def buscar_partidas_temporada():
    """
    Busca as partidas do Brasileirão Série A 2026.
    """
    return fazer_requisicao(
        "/competitions/BSA/matches?season=2026"
    )


def buscar_rodada_atual():
    """
    Descobre a rodada atual do Brasileirão 2026.
    """
    dados = fazer_requisicao(
        "/competitions/BSA?season=2026"
    )

    return dados["currentSeason"]["currentMatchday"]


def testar_foto_jogador(nome):
    """
    Procura um jogador no TheSportsDB e mostra os dados encontrados.
    """
    nome_busca = quote(nome.replace(" ", "_"))

    print("NOME:", nome)
    print("BUSCA:", nome_busca)

    url = (
        "https://www.thesportsdb.com/api/v1/json/123/"
        f"searchplayers.php?p={nome_busca}"
    )

    requisicao = Request(url)

    try:
        with urlopen(requisicao, timeout=10) as resposta:
            dados = json.loads(
                resposta.read().decode("utf-8")
            )

        print("==============================")
        print("JOGADOR:", nome)
        print("==============================")
        print(dados)

    except HTTPError as erro:
        print(f"Erro HTTP {erro.code} ao buscar {nome}")

    except URLError as erro:
        print(
            f"Erro de conexão ao buscar {nome}: {erro.reason}"
        )


def buscar_classificacao():
    """
    Busca a classificação do Brasileirão Série A 2026.
    """
    return fazer_requisicao(
        "/competitions/BSA/standings?season=2026"
    )


def buscar_artilharia():
    """
    Busca os artilheiros do Brasileirão Série A 2026.
    """
    dados = fazer_requisicao(
        "/competitions/BSA/scorers?season=2026&limit=100"
    )

    print("================================")
    print("DADOS DOS ARTILHEIROS")
    print("================================")

    for jogador in dados.get("scorers", [])[:3]:
        print(jogador)

    return dados



@lru_cache(maxsize=256)
def buscar_foto_jogador(nome, time=None):
    """
    Busca a foto de um jogador no TheSportsDB.
    Guarda os resultados para evitar requisições repetidas.
    Confere o nome e, se informado, o clube.
    """

    def normalizar_nome(texto):
        texto = unicodedata.normalize("NFD", texto)
        texto = "".join(
            caractere
            for caractere in texto
            if unicodedata.category(caractere) != "Mn"
        )
        return texto.strip().lower()

    nome_busca = quote(nome.replace(" ", "_"))

    url = (
        "https://www.thesportsdb.com/api/v1/json/123/"
        f"searchplayers.php?p={nome_busca}"
    )

    requisicao = Request(url)

    try:
        with urlopen(requisicao, timeout=10) as resposta:
            dados = json.loads(
                resposta.read().decode("utf-8")
            )

        jogadores = dados.get("player") or []
        nome_procurado = normalizar_nome(nome)
        time_procurado = normalizar_nome(time) if time else None

        for jogador in jogadores:
            nome_encontrado = normalizar_nome(
                jogador.get("strPlayer") or ""
            )

            if nome_encontrado != nome_procurado:
                continue

            if time_procurado:
                time_encontrado = normalizar_nome(
                    jogador.get("strTeam") or ""
                )

                if time_encontrado != time_procurado:
                    continue

            foto = (
                jogador.get("strCutout")
                or jogador.get("strThumb")
            )

            if foto:
                print("FOTO ENCONTRADA:", nome, foto)
                return foto

        print("FOTO NÃO ENCONTRADA:", nome)
        return None

    except HTTPError as erro:
        if erro.code == 429:
            print(
                f"LIMITE DE REQUISIÇÕES ATINGIDO ao buscar {nome}. "
                "Tente novamente mais tarde."
            )
        else:
            print(f"ERRO HTTP {erro.code} AO BUSCAR FOTO DE {nome}")

        return None

    except (URLError, TimeoutError, OSError, ValueError) as erro:
        print(f"ERRO AO BUSCAR FOTO DE {nome}: {erro}")
        return None



def buscar_rodada(rodada):
    """
    Busca os jogos de uma rodada específica.
    Filtra pelo matchday real de cada partida.
    """
    dados = buscar_partidas_temporada()

    jogos_rodada = []

    for jogo in dados["matches"]:
        if jogo.get("matchday") == rodada:
            jogos_rodada.append(jogo)

    return {
        "matches": jogos_rodada
    }


if __name__ == "__main__":

    dados = buscar_partidas_temporada()

    print("================================")
    print("PARTIDAS DA API")
    print("================================")

    print("==============================")
    print("TESTE FOTOS")
    print("==============================")

    print(
        "Rafael:",
        buscar_foto_jogador("Rafael Carvalheira")
    )

    print(
        "Bidon:",
        buscar_foto_jogador("Bidon")
    )

    print(
        "Gonzalo Plata:",
        buscar_foto_jogador("Gonzalo Plata")
    )

    for jogo in dados["matches"]:
        if jogo.get("matchday") in [24, 25, 26]:
            print(
                "MATCHDAY:",
                jogo.get("matchday"),
                "|",
                jogo["homeTeam"]["name"],
                "x",
                jogo["awayTeam"]["name"],
                "| STATUS:",
                jogo["status"],
                "| DATA:",
                jogo["utcDate"]
            )
