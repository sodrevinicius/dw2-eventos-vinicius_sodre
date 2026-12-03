document.addEventListener("DOMContentLoaded", () => {
    const inputBusca = document.getElementById("busca-evento");
    const listaEventos = document.getElementById("lista-eventos");

    // 1. Busca assíncrona na API REST (/api/eventos?q=...)
    if (inputBusca && listaEventos) {
        const perfil = listaEventos.dataset.perfil;

        inputBusca.addEventListener("input", async (e) => {
            const termo = encodeURIComponent(e.target.value.trim());
            try {
                const resposta = await fetch(`/api/eventos?q=${termo}`);
                if (!resposta.ok) throw new Error("Erro ao consultar eventos.");

                const eventos = await resposta.json();
                renderizarEventos(eventos, perfil);
            } catch (erro) {
                listaEventos.innerHTML = `<p class="alerta alerta-erro">${erro.message}</p>`;
            }
        });
    }

    function renderizarEventos(eventos, perfil) {
        if (eventos.length === 0) {
            listaEventos.innerHTML = "<p>Nenhum evento encontrado para o filtro informado.</p>";
            return;
        }

        listaEventos.innerHTML = eventos.map((e) => {
            const botoesAdmin = perfil === "organizador"
                ? `<div class="acoes">
                       <a href="/eventos/editar/${e.id}" class="btn-secundario">Editar</a>
                       <form method="post" action="/eventos/excluir/${e.id}" onsubmit="return confirm('Deseja excluir este evento?');">
                           <button type="submit" class="btn-perigo">Excluir</button>
                       </form>
                   </div>`
                : "";

            return `
                <article class="card">
                    <div class="card-topo">
                        <h2>${e.titulo}</h2>
                        <span class="tag-vagas">${e.vagas} vagas</span>
                    </div>
                    <p class="descricao">${e.descricao || "Sem descrição informada."}</p>
                    <p class="meta"><strong>Data:</strong> ${e.data_evento} às ${e.horario}</p>
                    <p class="meta"><strong>Local:</strong> ${e.local}</p>
                    ${botoesAdmin}
                </article>`;
        }).join("");
    }

    // 2. Consumo da API externa (BrasilAPI via back-end /api/feriados/2026)
    const btnFeriados = document.getElementById("btn-carregar-feriados");
    const listaFeriados = document.getElementById("lista-feriados");
    const statusFeriados = document.getElementById("status-feriados");

    if (btnFeriados && listaFeriados) {
        btnFeriados.addEventListener("click", async () => {
            statusFeriados.textContent = "Consultando BrasilAPI...";
            listaFeriados.innerHTML = "";
            try {
                const resposta = await fetch("/api/feriados/2026");
                const dados = await resposta.json();
                if (!resposta.ok) throw new Error(dados.erro || "Falha ao buscar feriados.");

                statusFeriados.textContent = `${dados.length} feriados nacionais encontrados para 2026:`;
                listaFeriados.innerHTML = dados
                    .map((f) => `<li><strong>${f.date}</strong> — ${f.name}</li>`)
                    .join("");
            } catch (erro) {
                statusFeriados.textContent = `Erro: ${erro.message}`;
            }
        });
    }

    // 3. Verificação automática de feriado ao escolher a data no formulário
    const inputData = document.getElementById("data_evento");
    const avisoFeriado = document.getElementById("aviso-feriado");

    if (inputData && avisoFeriado) {
        inputData.addEventListener("change", async () => {
            const dataSelecionada = inputData.value;
            if (!dataSelecionada) return;
            const ano = dataSelecionada.split("-")[0];

            try {
                const resposta = await fetch(`/api/feriados/${ano}`);
                if (!resposta.ok) return;
                const feriados = await resposta.json();
                const encontrado = feriados.find((f) => f.date === dataSelecionada);
                avisoFeriado.textContent = encontrado
                    ? `Atenção: esta data coincide com o feriado "${encontrado.name}".`
                    : "Data livre de feriados nacionais.";
            } catch {
                avisoFeriado.textContent = "";
            }
        });
    }
});