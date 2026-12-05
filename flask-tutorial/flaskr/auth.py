import functools  # ferramentas para criar "decoradores" (aqueles @ em cima de funções). Será usado mais abaixo no tutorial

# Importa várias ferramentas do Flask:
from flask import (
    Blueprint,        # um "bloco" de páginas que você cria separado do app principal
    flash,            # mostra mensagens rápidas ao usuário (ex: "senha errada")
    g,                # a "gavetinha" temporária de antes
    redirect,         # manda o navegador para outra página
    render_template,  # entrega um arquivo HTML da pasta templates
    request,          # guarda o que o navegador enviou (ex: dados do formulário)
    session,          # memória que dura entre páginas, usada para lembrar quem está logado
    url_for           # descobre o endereço de uma página pelo nome da função
)

# Funções para proteger senhas:
from werkzeug.security import check_password_hash, generate_password_hash
# generate_password_hash: transforma "1234" em um texto embaralhado, para não guardar a senha de verdade
# check_password_hash: confere se a senha digitada bate com a embaralhada

# Importa a função get_db do arquivo db.py (a que abre o banco)
from flaskr.db import get_db

# Cria o bloco de páginas de login:
# 'auth'            = nome do bloco
# __name__          = onde ele está (o mesmo __name__ de antes)
# url_prefix='/auth' = todas as páginas desse bloco começam com /auth
bp = Blueprint('auth', __name__, url_prefix='/auth')

# Cria a página /auth/register (o /auth vem do url_prefix do Blueprint).
# methods=('GET', 'POST'): a página aceita dois tipos de pedido:
#   GET  = o navegador só quer ver a página
#   POST = o navegador está enviando um formulário
@bp.route('/register', methods=('GET', 'POST'))
def register():
    # Se o pedido é POST, o usuário apertou o botão de enviar o formulário
    if request.method == 'POST':
        # Pega o que foi digitado. 'username' e 'password' são os "name" dos campos no HTML
        username = request.form['username']
        password = request.form['password']

        db = get_db()   # abre a conexão com o banco
        error = None    # começa sem nenhum erro

        # Confere se os campos foram preenchidos
        if not username:                      # "not username" = está vazio
            error = 'Username is required.'
        elif not password:
            error = 'Password is required.'

        # Se não deu erro até aqui, tenta salvar no banco
        if error is None:
            try:
                db.execute(
                    # Insere uma linha nova na tabela user.
                    # Os ? são espaços reservados, preenchidos com os valores abaixo.
                    # Isso protege o banco contra ataques (nunca monte o SQL juntando texto).
                    "INSERT INTO user (username, password) VALUES (?, ?)",
                    # Guarda a senha embaralhada, nunca a senha de verdade
                    (username, generate_password_hash(password)),
                )
                db.commit()  # confirma a gravação (sem isso, nada é salvo)

            except db.IntegrityError:
                # O banco recusou. Aqui só acontece se o username já existe,
                # por causa do UNIQUE que estava no schema.sql
                error = f"User {username} is already registered."

            else:
                # O "else" do try roda quando NÃO deu erro nenhum.
                # Manda o usuário para a página de login.
                # url_for("auth.login") = "o endereço da função login do bloco auth"
                return redirect(url_for("auth.login"))

        # Se chegou aqui, deu algum erro.
        # flash guarda a mensagem para ser mostrada na próxima página que carregar
        flash(error)

    # Chega aqui em dois casos: (1) pedido GET (só abrir a página) ou (2) deu erro no POST.
    # Mostra o formulário de cadastro.
    return render_template('auth/register.html')

# Cria a página /auth/login. Aceita GET (abrir a página) e POST (enviar o formulário)
@bp.route('/login', methods=('GET', 'POST'))
def login():
    # Se é POST, o usuário apertou o botão de entrar
    if request.method == 'POST':
        # Pega o que foi digitado no formulário
        username = request.form['username']
        password = request.form['password']

        db = get_db()   # abre a conexão com o banco
        error = None    # começa sem erro

        # Procura no banco o usuário com esse nome.
        # O ? é preenchido com o username (protege contra ataques).
        # (username,) com vírgula é de propósito: o Python exige uma lista de valores, mesmo com um só.
        # fetchone() pega a primeira linha encontrada. Se não achar nenhuma, devolve None.
        user = db.execute(
            'SELECT * FROM user WHERE username = ?', (username,)
        ).fetchone()

        # Confere os dados
        if user is None:
            # Não achou ninguém com esse nome
            error = 'Incorrect username.'
        elif not check_password_hash(user['password'], password):
            # Achou o usuário, mas a senha digitada não bate com a embaralhada do banco.
            # user['password'] funciona por causa do row_factory = sqlite3.Row do db.py
            error = 'Incorrect password.'

        # Se não deu erro, o login está certo
        if error is None:
            session.clear()                 # limpa qualquer sessão antiga
            session['user_id'] = user['id'] # guarda o id de quem entrou
            return redirect(url_for('index'))  # manda para a página inicial

        # Se deu erro, guarda a mensagem para mostrar na tela
        flash(error)

    # Chega aqui se for GET, ou se deu erro. Mostra o formulário de login.
    return render_template('auth/login.html')

# Esse decorador diz: "rode esta função ANTES de qualquer página do site, não importa qual seja o endereço". Ela roda em todo pedido do navegador.
@bp.before_app_request
def load_logged_in_user():
    # Olha na session (a memória entre páginas) se tem um user_id guardado.
    # session.get('user_id') devolve None se não tiver nada, em vez de dar erro.
    user_id = session.get('user_id')

    if user_id is None:
        # Ninguém fez login. Guarda None na gaveta g.
        g.user = None
    else:
        # Alguém fez login. Busca no banco a linha desse usuário
        # e guarda na gaveta g, em g.user
        g.user = get_db().execute(
            'SELECT * FROM user WHERE id = ?', (user_id,)
        ).fetchone()
        
# Cria a página /auth/logout.
# Não tem methods=..., então aceita só GET (basta abrir o endereço, não precisa de formulário)
@bp.route('/logout')
def logout():
    # Apaga tudo que estava guardado na session, inclusive o user_id
    session.clear()

    # Manda o usuário para a página inicial
    return redirect(url_for('index'))

# Uma função que recebe outra função (a "view", ou seja, a página que você quer proteger)
def login_required(view):

    # Isso faz a função nova manter o nome e as informações da original.
    # Sem isso, o Flask se confundiria com os nomes das páginas.
    @functools.wraps(view)
    # Essa é a função "embrulho": ela roda NO LUGAR da página original
    # **kwargs = recebe quaisquer valores extras da página (ex: o id na URL) e repassa
    def wrapped_view(**kwargs):
        # g.user foi preenchido pelo load_logged_in_user.
        # Se for None, ninguém fez login.
        if g.user is None:
            # Manda a pessoa para a página de login
            return redirect(url_for('auth.login'))

        # Se tem alguém logado, deixa passar: roda a página original
        return view(**kwargs)

    # Devolve o embrulho, que vai substituir a página original
    return wrapped_view