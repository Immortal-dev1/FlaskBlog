import sqlite3  # biblioteca do Python para usar o banco SQLite

import click  # biblioteca para criar comandos de terminal (não é usada nesse trecho, só em outra parte do tutorial)
from flask import current_app, g  # current_app = o seu app; g = uma "gavetinha" temporária


def get_db():
    # "g" guarda coisas só durante UM pedido do navegador.
    # Aqui pergunta: ainda não existe uma conexão guardada na gaveta?
    if 'db' not in g:
        # Se não existe, abre uma conexão com o banco e guarda em g.db
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],  # caminho do arquivo do banco (definido na configuração do app)
            detect_types=sqlite3.PARSE_DECLTYPES  # converte tipos do banco (ex: datas) para tipos do Python
        )
        # Faz as linhas virem como dicionário: dá pra pegar row['nome'] em vez de row[0]
        g.db.row_factory = sqlite3.Row

    # Devolve a conexão (a nova, ou a que já estava guardada)
    return g.db


def close_db(e=None):
    # Tira a conexão da gaveta "g". Se não tiver nada, devolve None
    db = g.pop('db', None)

    # Se existia uma conexão aberta, fecha
    if db is not None:
        db.close()
        
def init_db():
    # Pega a conexão com o banco (usa aquela função get_db de antes)
    db = get_db()

    # Abre o arquivo schema.sql, que fica dentro da pasta do seu app.
    # "with" abre o arquivo e fecha sozinho quando terminar.
    # "f" é o nome que damos ao arquivo aberto.
    with current_app.open_resource('schema.sql') as f:
        # f.read() lê o conteúdo do arquivo (vem em bytes)
        # .decode('utf8') transforma em texto normal
        # executescript() executa todos os comandos SQL desse texto no banco
        db.executescript(f.read().decode('utf8'))


# Isso transforma a função abaixo em um comando de terminal chamado "init-db"
@click.command('init-db')
def init_db_command():
    """Clear the existing data and create new tables."""  # descrição do comando (aparece na ajuda)

    # Chama a função de cima, que cria as tabelas
    init_db()

    # Escreve essa mensagem no terminal, para você saber que deu certo
    click.echo('Initialized the database.')
    
def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)