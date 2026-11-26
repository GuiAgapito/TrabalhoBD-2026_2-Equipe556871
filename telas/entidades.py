# Configuração das telas de CRUD do administrador


def F(col, rotulo, tipo="texto", **kw):
    # col pode ser uma lista de colunas no caso de FK composta
    d = {"cols": [col] if isinstance(col, str) else col, "rotulo": rotulo, "tipo": tipo}
    d.update(kw)
    return d


SQL_USUARIOS = "SELECT id_usuario, CONCAT(nome, ' (', tipo, ')') FROM usuario ORDER BY nome"
SQL_LIVROS = "SELECT isbn, titulo FROM livro ORDER BY titulo"

ENTIDADES = {
    "Livros": {
        "titulo": "Livros", "tabela": "livro", "pk": ["isbn"],
        "listar": "SELECT * FROM livro ORDER BY titulo",
        "campos": [
            F("isbn", "ISBN (13 dígitos)"),
            F("titulo", "Título"),
            F("ano_lancamento", "Ano de lançamento", "int"),
            F("cod_editora", "Editora", "fk", sql="SELECT cod_editora, nome FROM editora ORDER BY nome"),
            F(["cod_categoria", "cod_subcategoria"], "Categoria / Subcategoria", "fk",
              sql="SELECT s.cod_categoria, s.cod_subcategoria, CONCAT(c.descricao, ' > ', s.descricao) "
                  "FROM subcategoria s JOIN categoria c ON c.cod_categoria = s.cod_categoria "
                  "ORDER BY c.descricao, s.descricao"),
            F("qtd_exemplares", "Qtd. exemplares (automática)", "int", somente_leitura=True),
        ],
    },
    "Exemplares": {
        "titulo": "Exemplares (deixe o Nº em branco para numerar automaticamente)",
        "tabela": "exemplar", "pk": ["isbn", "num_exemplar"],
        "listar": "SELECT * FROM exemplar ORDER BY isbn, num_exemplar",
        "campos": [
            F("isbn", "Livro", "fk", sql=SQL_LIVROS),
            F("num_exemplar", "Nº do exemplar", "int", auto=True),
        ],
    },
    "Autores": {
        "titulo": "Autores", "tabela": "autor", "pk": ["cod_autor"],
        "listar": "SELECT * FROM autor ORDER BY nome",
        "campos": [
            F("cod_autor", "Código", "int", auto=True),
            F("nome", "Nome"), F("email", "E-mail"), F("nacionalidade", "Nacionalidade"),
        ],
    },
    "Livro × Autor": {
        "titulo": "Autores de cada livro", "tabela": "livro_autor", "pk": ["isbn", "cod_autor"],
        "listar": "SELECT * FROM livro_autor ORDER BY isbn, autor_principal DESC",
        "campos": [
            F("isbn", "Livro", "fk", sql=SQL_LIVROS),
            F("cod_autor", "Autor", "fk", sql="SELECT cod_autor, nome FROM autor ORDER BY nome"),
            F("autor_principal", "Autor principal", "bool"),
        ],
    },
    "Categorias": {
        "titulo": "Categorias", "tabela": "categoria", "pk": ["cod_categoria"],
        "listar": "SELECT * FROM categoria ORDER BY descricao",
        "campos": [F("cod_categoria", "Código", "int", auto=True), F("descricao", "Descrição")],
    },
    "Subcategorias": {
        "titulo": "Subcategorias", "tabela": "subcategoria", "pk": ["cod_categoria", "cod_subcategoria"],
        "listar": "SELECT * FROM subcategoria ORDER BY cod_categoria, cod_subcategoria",
        "campos": [
            F("cod_categoria", "Categoria", "fk",
              sql="SELECT cod_categoria, descricao FROM categoria ORDER BY descricao"),
            F("cod_subcategoria", "Cód. subcategoria", "int"),
            F("descricao", "Descrição"),
        ],
    },
    "Editoras": {
        "titulo": "Editoras", "tabela": "editora", "pk": ["cod_editora"],
        "listar": "SELECT * FROM editora ORDER BY nome",
        "campos": [F("cod_editora", "Código", "int", auto=True), F("nome", "Nome")],
    },
    "Cursos": {
        "titulo": "Cursos", "tabela": "curso", "pk": ["cod_curso"],
        "listar": "SELECT * FROM curso ORDER BY nome_curso",
        "campos": [F("cod_curso", "Código", "int", auto=True), F("nome_curso", "Nome do curso")],
    },
    "Telefones": {
        "titulo": "Telefones dos usuários (sem limite de números por usuário)",
        "tabela": "telefone", "pk": ["id_usuario", "numero"],
        "listar": "SELECT * FROM telefone ORDER BY id_usuario, numero",
        "campos": [
            F("id_usuario", "Usuário", "fk", sql=SQL_USUARIOS),
            F("numero", "Número"),
        ],
    },
    "Tipos de usuário": {
        "titulo": "Regras por tipo de usuário (limite, prazo e multa)",
        "tabela": "tipo_usuario", "pk": ["tipo"],
        "listar": "SELECT * FROM tipo_usuario ORDER BY tipo",
        "campos": [
            F("tipo", "Tipo"), F("max_emprestimos", "Máx. de livros", "int"),
            F("prazo_dias", "Prazo (dias)", "int"), F("multa_dia", "Multa por dia (R$)", "decimal"),
        ],
    },
    "Empréstimos (cad.)": {
        "titulo": "Empréstimos (cabeçalho)", "tabela": "emprestimo", "pk": ["id_emprestimo"],
        "listar": "SELECT * FROM emprestimo ORDER BY id_emprestimo DESC",
        "campos": [
            F("id_emprestimo", "Nº", "int", auto=True),
            F("id_usuario", "Usuário", "fk", sql=SQL_USUARIOS),
            F("data_emprestimo", "Data do empréstimo", "data"),
        ],
    },
    "Itens de empréstimo": {
        "titulo": "Exemplares emprestados (a multa é calculada automaticamente na devolução)",
        "tabela": "item_emprestimo", "pk": ["id_emprestimo", "isbn", "num_exemplar"],
        "listar": "SELECT * FROM item_emprestimo ORDER BY id_emprestimo DESC, isbn",
        "campos": [
            F("id_emprestimo", "Empréstimo", "fk",
              sql="SELECT e.id_emprestimo, CONCAT(u.nome, ' em ', e.data_emprestimo) FROM emprestimo e "
                  "JOIN usuario u ON u.id_usuario = e.id_usuario ORDER BY e.id_emprestimo DESC"),
            F(["isbn", "num_exemplar"], "Exemplar", "fk",
              sql="SELECT x.isbn, x.num_exemplar, CONCAT(l.titulo, ' (ex. ', x.num_exemplar, ')') "
                  "FROM exemplar x JOIN livro l ON l.isbn = x.isbn ORDER BY l.titulo, x.num_exemplar"),
            F("data_prevista_devolucao", "Prev. devolução", "data"),
            F("data_devolucao", "Data de devolução", "data", obrig=False),
            F("valor_multa", "Multa (automática)", "decimal", somente_leitura=True),
        ],
    },
    "Reservas (cad.)": {
        "titulo": "Reservas (deixe a data em branco para usar o momento atual)",
        "tabela": "reserva", "pk": ["id_usuario", "isbn", "data_reserva"],
        "listar": "SELECT * FROM reserva ORDER BY data_reserva DESC",
        "campos": [
            F("id_usuario", "Usuário", "fk", sql=SQL_USUARIOS),
            F("isbn", "Livro", "fk", sql=SQL_LIVROS),
            F("data_reserva", "Data/hora da reserva", "datahora", auto=True),
        ],
    },
}
