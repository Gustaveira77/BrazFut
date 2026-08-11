console.log("🔥 BrazFut JS carregou!");


const jogos = document.querySelectorAll(".jogo");

console.log("Jogos encontrados:", jogos.length);


jogos.forEach((jogo) => {

    const golCasa = jogo.querySelector(".gol-casa");
    const golFora = jogo.querySelector(".gol-fora");


    golCasa.addEventListener("input", enviarResultado);

    golFora.addEventListener("input", enviarResultado);

});



function enviarResultado(event) {

    console.log("⚽ Resultado digitado!");


    const jogo = event.target.closest(".jogo");


    const timeCasa = jogo.dataset.casa;
    const timeFora = jogo.dataset.fora;


    const golCasa = jogo.querySelector(".gol-casa").value;
    const golFora = jogo.querySelector(".gol-fora").value;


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


    // Só envia quando os dois campos estiverem preenchidos
    if (golCasa === "" || golFora === "") {

        console.log("⏳ Aguardando os dois placares...");

        return;

    }


    console.log("🚀 Enviando resultado para Flask...");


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


    .then(resposta => {

        console.log("📡 Resposta recebida:", resposta.status);


        if (!resposta.ok) {

            throw new Error(
                "Servidor respondeu com erro: " + resposta.status
            );

        }


        return resposta.json();

    })


    .then(classificacao => {

        console.log("📊 Classificação recebida:", classificacao);


        const corpoTabela =
            document.getElementById("corpo-tabela");


        if (!corpoTabela) {

            console.error(
                "❌ Não encontrei #corpo-tabela!"
            );

            return;

        }


        // Limpa a tabela
        corpoTabela.innerHTML = "";


        classificacao.forEach((time, indice) => {


            const nome = time[0];

            const info = time[1];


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


            const linha = `

                <tr
                    id="${nome}"
                    class="${classeZona}"
                >

                    <td class="posicao">
                        ${indice + 1}
                    </td>


                    <td class="nome">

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


            corpoTabela.insertAdjacentHTML(
                "beforeend",
                linha
            );

        });


        console.log("✅ Tabela atualizada!");

    })


    .catch(erro => {

        console.error(
            "❌ ERRO AO ATUALIZAR:",
            erro
        );

    });

}