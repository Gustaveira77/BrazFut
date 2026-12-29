
console.log("🔥 BrazFut JS carregou!");


// ==================================================
// JOGOS
// ==================================================

const jogos = document.querySelectorAll(".jogo");

console.log("Jogos encontrados:", jogos.length);


// Adiciona o evento aos campos de gols

jogos.forEach((jogo) => {

    const golCasa = jogo.querySelector(".gol-casa");
    const golFora = jogo.querySelector(".gol-fora");

    if (!golCasa || !golFora) {
        return;
    }

    golCasa.addEventListener("input", enviarResultado);
    golFora.addEventListener("input", enviarResultado);

});


// ==================================================
// ENVIAR RESULTADO PARA O FLASK
// ==================================================

function enviarResultado(event) {

    console.log("⚽ Resultado digitado!");

    // Descobre qual card de jogo foi alterado

    const jogo = event.target.closest(".jogo");

    // Pega os dois times

    const timeCasa = jogo.dataset.casa;
    const timeFora = jogo.dataset.fora;

    // Pega os placares digitados

    const golCasaInput = jogo.querySelector(".gol-casa");
    const golForaInput = jogo.querySelector(".gol-fora");

    const golCasa = golCasaInput.value === ""
        ? 0
        : Number(golCasaInput.value);

    const golFora = golForaInput.value === ""
        ? 0
        : Number(golForaInput.value);

    console.log(
        "Jogo:",
        timeCasa,
        "x",
        timeFora,
        "|",
        golCasa,
        "x",
        golFora
    );

    console.log("🚀 Enviando resultado para Flask...");

    // Envia os dados para o Flask

    fetch("/atualizar", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            casa: timeCasa,
            fora: timeFora,
            golsCasa: Number(golCasa),
            golsFora: Number(golFora)

        })

    })

    // ==================================================
    // RESPOSTA DO FLASK
    // ==================================================

    .then(resposta => {

        console.log(
            "📡 Resposta recebida:",
            resposta.status
        );

        if (!resposta.ok) {

            throw new Error(
                "Servidor respondeu com erro: " + resposta.status
            );

        }

        return resposta.json();

    })

    // ==================================================
    // ATUALIZAR TABELA DO SIMULADOR
    // ==================================================

    .then(resposta => {

        console.log(
            "📊 Resposta recebida:",
            resposta
        );

        if (!resposta.sucesso) {

            console.error(
                "❌ O servidor não confirmou a simulação."
            );

            return;
        }

        const classificacao = resposta.classificacao;

        console.log(
            "📊 Classificação simulada:",
            classificacao
        );

        // Pegamos a tabela do SIMULADOR,
        // não a tabela real.

        const corpoTabelaSimulacao =
            document.getElementById("corpo-tabela-simulacao");

        if (!corpoTabelaSimulacao) {

            console.error(
                "❌ Não encontrei #corpo-tabela-simulacao!"
            );

            return;

        }

        // Limpa a tabela simulada

        corpoTabelaSimulacao.innerHTML = "";

        // Percorre todos os times recebidos do Flask

        classificacao.forEach((time, indice) => {

            const nome = time[0];
            const info = time[1];

            // Descobre a zona de classificação

            let classeZona = "";

            // Libertadores

            if (indice <= 3) {

                classeZona = "libertadores";

            }

            // Pré-Libertadores

            else if (indice === 4) {

                classeZona = "pre-libertadores";

            }

            // Sul-Americana

            else if (indice >= 5 && indice <= 10) {

                classeZona = "sulamericana";

            }

            // Rebaixamento

            else if (indice >= 16) {

                classeZona = "rebaixamento";

            }

            // Monta uma linha da tabela

            const linha = `

                <tr
                    id="${nome}"
                    class="${classeZona}"
                >

                    <td class="posicao">
                        ${indice + 1}
                    </td>

                    <td class="nome-time">

                        <img
                            class="escudo"
                            src="${escudos[nome]}"
                            alt="${nome}"
                        >

                        <span>
                            ${nome}
                        </span>

                    </td>

                    <td>
                        ${info.pontos}
                    </td>

                    <td>
                        ${info.jogos}
                    </td>

                    <td>
                        ${info.vitorias}
                    </td>

                    <td>
                        ${info.empates}
                    </td>

                    <td>
                        ${info.derrotas}
                    </td>

                    <td>
                        ${info.gols_pro}
                    </td>

                    <td>
                        ${info.gols_contra}
                    </td>

                    <td>
                        ${info.saldo}
                    </td>

                </tr>

            `;

            // Coloca a linha dentro da tabela simulada

            corpoTabelaSimulacao.insertAdjacentHTML(
                "beforeend",
                linha
            );

        });

        console.log("✅ Tabela simulada atualizada!");

    })

    // ==================================================
    // TRATAMENTO DE ERRO
    // ==================================================

    .catch(erro => {

        console.error(
            "❌ ERRO AO ATUALIZAR:",
            erro
        );

    });

}


// ==================================================
// ATIVAR INPUTS DO SIMULADOR
// ==================================================

function ativarInputsSimulador() {

    jogos.forEach((jogo) => {

        const placar = jogo.querySelector(".placar");
        const placarFuturo = jogo.querySelector(".placar-futuro");

        if (!placar || !placarFuturo) {
            return;
        }

        placar.innerHTML = `

            <input
                type="number"
                class="gol-casa"
                min="0"
                placeholder="0"
            >

            <span class="vs">×</span>

            <input
                type="number"
                class="gol-fora"
                min="0"
                placeholder="0"
            >

        `;

        const golCasa = placar.querySelector(".gol-casa");
        const golFora = placar.querySelector(".gol-fora");

        golCasa.addEventListener("input", enviarResultado);
        golFora.addEventListener("input", enviarResultado);

    });

}


// ==================================================
// DESATIVAR INPUTS DO SIMULADOR
// ==================================================

function desativarInputsSimulador() {

    jogos.forEach((jogo) => {

        const placar = jogo.querySelector(".placar");

        if (!placar) {
            return;
        }

        const golCasa = placar.querySelector(".gol-casa");
        const golFora = placar.querySelector(".gol-fora");

        if (!golCasa || !golFora) {
            return;
        }

        placar.innerHTML = `

            <span class="placar-futuro">
                ×
            </span>

        `;

    });

}


// ==================================================
// CONTROLE DAS TABELAS
// ==================================================

const opcoesTabela =
    document.querySelectorAll(".opcao-tabela");

const conteudoClassificacao =
    document.getElementById("conteudo-classificacao");

const conteudoSimulador =
    document.getElementById("conteudo-simulador");

const conteudoArtilharia =
    document.getElementById("conteudo-artilharia");

// Localiza a legenda de classificação
const legendaClassificacao =
    document.getElementById("legenda-classificacao");

// Localiza a área dos jogos

const areaJogos =
    document.querySelector(".jogos-area");


// ==================================================
// ESTADO INICIAL
// ==================================================

conteudoClassificacao.style.display = "block";

conteudoSimulador.style.display = "none";

conteudoArtilharia.style.display = "none";

if (areaJogos) {
    areaJogos.style.display = "block";
}


// ==================================================
// CLIQUE NOS BOTÕES
// ==================================================

opcoesTabela.forEach((botao) => {

    botao.addEventListener("click", () => {

        // Descobre qual botão foi clicado

        const tabelaEscolhida = botao.dataset.tabela;

        console.log(
            "📋 Tabela escolhida:",
            tabelaEscolhida
        );

        // Remove a classe ativa de todos os botões

        opcoesTabela.forEach((opcao) => {
            opcao.classList.remove("ativa");
        });

        // Ativa somente o botão clicado

        botao.classList.add("ativa");

        // Esconde todos os conteúdos

        conteudoClassificacao.style.display = "none";
        conteudoSimulador.style.display = "none";
        conteudoArtilharia.style.display = "none";


        // ==================================================
        // CONTROLE DOS JOGOS LATERAIS
        // ==================================================

        if (areaJogos) {

            if (tabelaEscolhida === "artilharia") {

                // Esconde os jogos sem alterar a largura da tabela

                areaJogos.style.display = "none";

            } else {

                // Mostra os jogos novamente

                areaJogos.style.display = "block";

            }

        }

        // ==================================================
// CONTROLE DA LEGENDA
// ==================================================

if (legendaClassificacao) {

    if (tabelaEscolhida === "artilharia") {

        legendaClassificacao.style.display = "none";

    } else {

        legendaClassificacao.style.display = "block";

    }

}


        // ==================================================
        // MOSTRA A TELA ESCOLHIDA
        // ==================================================

        if (tabelaEscolhida === "classificacao") {

            conteudoClassificacao.style.display = "block";

            desativarInputsSimulador();

        }

        else if (tabelaEscolhida === "simulador") {

            conteudoSimulador.style.display = "block";

            ativarInputsSimulador();

        }

        else if (tabelaEscolhida === "artilharia") {

            conteudoArtilharia.style.display = "block";

            desativarInputsSimulador();

        }

    });

});
