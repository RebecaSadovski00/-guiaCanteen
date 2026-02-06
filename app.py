from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for

app = Flask(__name__) 
app.secret_key = "chave-secreta-super-segura"

USUARIO_SALDO = 39.40

#teste
# -----------------------------
# USUÁRIOS CADASTRADOS (SIMULADO)
# -----------------------------
USUARIOS = {
    "admin": {
        "senha": "admin123",
        "tipo": "admin"
    }
}


# -----------------------------
# HISTÓRICO DE PEDIDOS
# -----------------------------
HISTORICO_PEDIDOS = {
    "admin": [
        {"itens": ["Executivo de Alcatra", "Suco de Laranja"], "total": 38.90, "data": "04/02/2026 12:30"},
        {"itens": ["Lasanha Bolonhesa"], "total": 30.00, "data": "03/02/2026 18:10"}
    ]
}


# -----------------------------
# FUNÇÃO IA
# -----------------------------
def gerar_insight_ia(itens):
    if not itens:
        return "Dica: Experimente nosso combo do dia na próxima!"

    texto_pedido = " ".join(itens).lower()

    if "prato" in texto_pedido or "alcatra" in texto_pedido:
        return "IA Sugere: Prato proteico! Que tal uma fruta de sobremesa para equilibrar?"
    elif "lanche" in texto_pedido or "hamburguer" in texto_pedido:
        return "IA Sugere: Sexta é dia de batata frita em dobro. Não perca!"
    else:
        return "IA Sugere: Ótima escolha! Esse é um dos itens mais pedidos da semana."


# -----------------------------
# LOGIN OBRIGATÓRIO
# -----------------------------
def login_obrigatorio():
    if "usuario" not in session:
        return False
    return True
def admin_obrigatorio():
    if "usuario" not in session:
        return False
    if session.get("tipo") != "admin":
        return False
    return True


# -----------------------------
# ROTAS LOGIN
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        if usuario in USUARIOS and USUARIOS[usuario]["senha"] == senha:
            session["usuario"] = usuario
            session["tipo"] = USUARIOS[usuario]["tipo"]
            return redirect(url_for("index"))

        return render_template("login.html", erro="Usuário ou senha incorretos!")

    return render_template("login.html")


@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    if request.method == "POST":
        usuario = request.form.get("usuario")
        senha = request.form.get("senha")

        if usuario in USUARIOS:
            return render_template("registrar.html", erro="Esse usuário já existe!")

        USUARIOS[usuario] = {
            "senha": senha,
            "tipo": "usuario"
        }

        HISTORICO_PEDIDOS[usuario] = []

        return redirect(url_for("login"))

    return render_template("registrar.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# -----------------------------
# ROTAS PRINCIPAIS
# -----------------------------
@app.route("/")
def index():
    if not login_obrigatorio():
        return redirect(url_for("login"))

    if session.get("tipo") == "admin":
        return redirect(url_for("painel_admin"))

    return render_template("index.html")



@app.route("/carrinho")
def carrinho():
    if not login_obrigatorio():
        return redirect(url_for("login"))

    if session.get("tipo") == "admin":
        return redirect(url_for("painel_admin"))

    return render_template("carrinho.html", saldo=USUARIO_SALDO)



@app.route("/meus_pedidos")
def meus_pedidos():
    if not login_obrigatorio():
        return redirect(url_for("login"))

    usuario = session.get("usuario")
    pedidos = HISTORICO_PEDIDOS.get(usuario, [])

    return render_template("meus_pedidos.html", pedidos=pedidos, usuario=usuario)

@app.route("/painel_admin")
def painel_admin():
    if not admin_obrigatorio():
        return redirect(url_for("index"))

    # Junta todos os pedidos de todos os usuários
    todos_pedidos = []
    for usuario, lista in HISTORICO_PEDIDOS.items():
        for pedido in lista:
            todos_pedidos.append({
                "usuario": usuario,
                "itens": pedido["itens"],
                "total": pedido["total"],
                "data": pedido["data"]
            })

    # Total de pedidos
    total_pedidos = len(todos_pedidos)

    # Lucro total
    lucro_total = sum(p["total"] for p in todos_pedidos)

    # Ticket médio
    ticket_medio = lucro_total / total_pedidos if total_pedidos > 0 else 0

    # Usuários ativos (que fizeram pedido)
    usuarios_ativos = set()
    for p in todos_pedidos:
        usuarios_ativos.add(p["usuario"])

    total_usuarios_ativos = len(usuarios_ativos)

    # Contagem de itens mais pedidos
    contagem_itens = {}
    for p in todos_pedidos:
        for item in p["itens"]:
            contagem_itens[item] = contagem_itens.get(item, 0) + 1

    itens_mais_pedidos = sorted(contagem_itens.items(), key=lambda x: x[1], reverse=True)

    # Ranking usuários que mais gastaram
    gasto_por_usuario = {}
    for p in todos_pedidos:
        gasto_por_usuario[p["usuario"]] = gasto_por_usuario.get(p["usuario"], 0) + p["total"]

    ranking_usuarios = sorted(gasto_por_usuario.items(), key=lambda x: x[1], reverse=True)

    # Últimos pedidos (os 5 mais recentes pelo final da lista)
    ultimos_pedidos = todos_pedidos[-5:]
    ultimos_pedidos.reverse()

    return render_template(
        "painel_admin.html",
        lucro_total=lucro_total,
        total_pedidos=total_pedidos,
        total_usuarios_ativos=total_usuarios_ativos,
        ticket_medio=ticket_medio,
        todos_pedidos=todos_pedidos,
        itens_mais_pedidos=itens_mais_pedidos,
        ranking_usuarios=ranking_usuarios,
        ultimos_pedidos=ultimos_pedidos
    )



# -----------------------------
# PAGAMENTO
# -----------------------------
@app.route('/api/pagar', methods=['POST'])
def processar_pagamento():
    if not login_obrigatorio():
        return jsonify({"status": "nao_logado"}), 401

    # ADMIN NÃO PODE COMPRAR
    if session.get("tipo") == "admin":
        return jsonify({"status": "admin_nao_pode_comprar"}), 403

    global USUARIO_SALDO  # ✅ TEM QUE FICAR AQUI EM CIMA

    try:
        dados = request.get_json()
        metodo = dados.get('metodo')
        valor_compra = float(dados.get('valor', 0.0))
        itens = dados.get('itens', [])

        mensagem_ia = gerar_insight_ia(itens)

        usuario = session.get("usuario")

        pedido = {
            "itens": itens,
            "total": valor_compra,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M")
        }

        # -------------------
        # PAGAMENTO CRACHÁ
        # -------------------
        if metodo == 'cracha':
            if USUARIO_SALDO >= valor_compra:
                USUARIO_SALDO -= valor_compra

                HISTORICO_PEDIDOS.setdefault(usuario, []).append(pedido)

                return jsonify({
                    'status': 'aprovado',
                    'novo_saldo': USUARIO_SALDO,
                    'recomendacao_ia': mensagem_ia
                })

            else:
                return jsonify({
                    'status': 'saldo_insuficiente',
                    'saldo_atual': USUARIO_SALDO
                })

        # -------------------
        # PAGAMENTO PIX
        # -------------------
        elif metodo == 'pix':
            HISTORICO_PEDIDOS.setdefault(usuario, []).append(pedido)

            return jsonify({
                'status': 'pix_gerado',
                'pix_code': '000201BR.GOV.BCB.PIX...123456',
                'recomendacao_ia': mensagem_ia
            })

        # -------------------
        # PAGAMENTO CARTÃO
        # -------------------
        elif metodo == 'cartao':
            HISTORICO_PEDIDOS.setdefault(usuario, []).append(pedido)

            return jsonify({
                'status': 'aprovado',
                'recomendacao_ia': mensagem_ia
            })

        return jsonify({'status': 'erro_metodo_invalido'})

    except Exception as e:
        print(f"ERRO NO PYTHON: {e}")
        return jsonify({'status': 'erro_servidor', 'detalhe': str(e)}), 500



# -----------------------------
# SUCESSO / RECARGA
# -----------------------------
@app.route('/sucesso')
def sucesso():
    if not login_obrigatorio():
        return redirect(url_for("login"))

    return render_template('sucesso.html', saldo=USUARIO_SALDO)


@app.route('/recarga')
def recarga():
    if not login_obrigatorio():
        return redirect(url_for("login"))

    return render_template('recarga.html', saldo=USUARIO_SALDO)



@app.route('/api/recarregar', methods=['POST'])
def processar_recarga():
    if not login_obrigatorio():
        return jsonify({"status": "nao_logado"}), 401

    dados = request.get_json()
    valor = float(dados.get('valor', 0))

    global USUARIO_SALDO

    if valor > 0:
        USUARIO_SALDO += valor
        return jsonify({'status': 'ok', 'novo_saldo': USUARIO_SALDO})

    return jsonify({'status': 'erro'})


# -----------------------------
# INICIAR
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
