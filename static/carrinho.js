document.addEventListener("DOMContentLoaded", () => {
    const botoes = document.querySelectorAll("button[data-nome]");
    const listaCarrinho = document.getElementById("lista-carrinho");
    const subtotalEl = document.getElementById("subtotal");
    const totalEl = document.getElementById("total");

    let carrinho = JSON.parse(localStorage.getItem("carrinho")) || [];

    function salvarCarrinho() {
        localStorage.setItem("carrinho", JSON.stringify(carrinho));
    }

    function atualizarTotais() {
        let subtotal = carrinho.reduce((acc, item) => acc + item.preco * item.qtd, 0);

        subtotalEl.textContent = `R$ ${subtotal.toFixed(2).replace(".", ",")}`;
        totalEl.textContent = `R$ ${subtotal.toFixed(2).replace(".", ",")}`;
    }

    function renderCarrinho() {
        listaCarrinho.innerHTML = "";

        carrinho.forEach((item, index) => {
            const div = document.createElement("div");
            div.className = "flex gap-4";

            div.innerHTML = `
                <div class="flex-1 min-w-0">
                    <div class="flex justify-between items-start">
                        <h4 class="text-black dark:text-white text-sm font-bold truncate">
                            ${item.nome}
                        </h4>
                        <button data-index="${index}" class="remover text-gray-400 hover:text-red-500">
                            <span class="material-symbols-outlined text-lg">delete</span>
                        </button>
                    </div>

                    <div class="mt-3 flex items-center justify-between">
                        <div class="flex items-center gap-3 bg-[#1e2a4a] rounded-xl px-3 py-1 shadow-md">

                        <button data-index="${index}" class="menos text-white hover:scale-110 transition">
                            <span class="material-symbols-outlined text-sm">remove</span>
                        </button>

                        <span class="text-sm font-bold text-white">
                            ${item.qtd}
                        </span>

                        <button data-index="${index}" class="mais text-white hover:scale-110 transition">
                            <span class="material-symbols-outlined text-sm">add</span>
                        </button>

                    </div>


                        <span class="text-sm font-bold text-black dark:text-white">
                            R$ ${(item.preco * item.qtd).toFixed(2).replace(".", ",")}
                        </span>
                    </div>
                </div>
            `;

            listaCarrinho.appendChild(div);
        });

        atualizarTotais();
        salvarCarrinho(); // <-- salva sempre
    }

    botoes.forEach(botao => {
        botao.addEventListener("click", () => {
            const nome = botao.dataset.nome;
            const preco = parseFloat(botao.dataset.preco);

            const existente = carrinho.find(item => item.nome === nome);

            if (existente) {
                existente.qtd++;
            } else {
                carrinho.push({ nome, preco, qtd: 1 });
            }

            renderCarrinho();
        });
    });

    listaCarrinho.addEventListener("click", (e) => {
        const botao = e.target.closest("button");
        if (!botao) return;

        const index = botao.dataset.index;
        if (index === undefined) return;

        if (botao.classList.contains("mais")) {
            carrinho[index].qtd++;
        }

        if (botao.classList.contains("menos")) {
            carrinho[index].qtd--;
            if (carrinho[index].qtd <= 0) {
                carrinho.splice(index, 1);
            }
        }

        if (botao.classList.contains("remover")) {
            carrinho.splice(index, 1);
        }

        renderCarrinho();
    });

    // Renderiza automaticamente quando abrir a página
    renderCarrinho();
});
