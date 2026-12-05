-- Apaga a tabela "user" se ela já existir (para começar do zero)
DROP TABLE IF EXISTS user;
-- Apaga a tabela "post" se ela já existir
DROP TABLE IF EXISTS post;

-- Cria a tabela de usuários
CREATE TABLE user (
    -- id: número único de cada usuário. O banco conta sozinho (1, 2, 3...)
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    -- username: texto. UNIQUE = não pode ter dois iguais. NOT NULL = não pode ficar vazio
    username TEXT UNIQUE NOT NULL,
    -- password: texto, obrigatório
    password TEXT NOT NULL
);

-- Cria a tabela de posts (publicações)
CREATE TABLE post (
    -- id: número único de cada post, contado sozinho
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    -- author_id: o id do usuário que escreveu o post
    author_id INTEGER NOT NULL,
    -- created: data e hora. Se você não informar, o banco preenche com o momento atual
    created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- title: título do post, obrigatório
    title TEXT NOT NULL,
    -- body: texto do post, obrigatório
    body TEXT NOT NULL,
    -- Liga o author_id da tabela post ao id da tabela user
    FOREIGN KEY (author_id) REFERENCES user (id)
);