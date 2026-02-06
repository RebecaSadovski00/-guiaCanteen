document.addEventListener("DOMContentLoaded", () => {
    const listaCarrinho = document.getElementById("lista-carrinho");
    const totalPedidoEl = document.getElementById("total-pedido");

    let carrinho = JSON.parse(localStorage.getItem("carrinho")) || [];

    function atualizarTotal() {
        let total = carrinho.reduce((acc, item) => acc + item.preco * item.qtd, 0);
        totalPedidoEl.textContent = `R$ ${total.toFixed(2).replace(".", ",")}`;
        return total;
    }

    function renderCarrinho() {
        listaCarrinho.innerHTML = "";

        if (carrinho.length === 0) {
            listaCarrinho.innerHTML = `
                <p class="text-gray-500 text-center py-6">Seu carrinho está vazio.</p>
            `;
            atualizarTotal();
            return;
        }

        carrinho.forEach(item => {
            const div = document.createElement("div");
            div.className = "bg-white rounded-xl p-4 flex justify-between items-center shadow-sm";

            div.innerHTML = `
                <div>
                    <p class="font-bold">${item.nome}</p>
                    <p class="text-sm text-gray-500">Qtd: ${item.qtd}</p>
                </div>

                <p class="font-bold text-[#136dec]">
                    R$ ${(item.preco * item.qtd).toFixed(2).replace(".", ",")}
                </p>
            `;

            listaCarrinho.appendChild(div);
        });

        atualizarTotal();
    }

    renderCarrinho();

    // deixa disponível globalmente para o botão pagar usar
    window.getCarrinho = () => carrinho;
    window.getTotal = () => atualizarTotal();
});
