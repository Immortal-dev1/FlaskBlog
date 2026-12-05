import os  # mexer com pastas e caminhos

from flask import Flask, render_template
from . import db    # o arquivo db.py (banco de dados)
from . import auth  # NOVO: o arquivo auth.py (login e cadastro), da mesma pasta


def create_app(test_config=None):
    # Cria o app. instance_relative_config=True = os arquivos de configuração ficam na pasta "instance"
    app = Flask(__name__, instance_relative_config=True)

    # Configurações padrão do app
    app.config.from_mapping(
        SECRET_KEY='dev',  # chave secreta (troque num site de verdade)
        DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite'),  # onde fica o arquivo do banco
    )

    # NOVO: escolhe de onde vêm as configurações
    if test_config is None:
        # Uso normal: tenta ler o arquivo instance/config.py.
        # Se esse arquivo não existir, tudo bem (silent=True não dá erro).
        # Num site de verdade, é lá que você coloca a SECRET_KEY de verdade.
        app.config.from_pyfile('config.py', silent=True)
    else:
        # Em testes: usa as configurações que foram passadas na função
        app.config.from_mapping(test_config)

    # NOVO: cria a pasta "instance" (onde fica o banco)
    try:
        os.makedirs(app.instance_path)  # cria a pasta
    except OSError:
        pass  # se a pasta já existe, dá erro, e o "pass" ignora (não faz nada)

    # Liga as funções do banco (fechar conexão e comando init-db)
    db.init_app(app)

    # NOVO: encaixa o bloco de login no app.
    # Sem essa linha, as páginas /auth/... não existiriam.
    app.register_blueprint(auth.bp)

    # NOVO: uma página de teste, no endereço /hello
    @app.route('/hello')
    def hello():
        return 'Hello, World!'

    # TESTE: página inicial provisória (o tutorial cria a de verdade no blog)
    @app.route('/')
    def index():
        return render_template('index.html')

    # Devolve o app pronto
    return app