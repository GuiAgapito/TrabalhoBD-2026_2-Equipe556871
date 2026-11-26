-- Equipe 556871 
-- Guilherme Agapito Lima 557609
-- Gustavo Paiva Aragão 556871
-- Vitória Emilly Santos Melo 557520

DROP DATABASE IF EXISTS equipe556871;
CREATE DATABASE equipe556871 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE equipe556871;

-- tabela curso
CREATE TABLE curso (
  cod_curso INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome_curso VARCHAR(100) NOT NULL,
  PRIMARY KEY (cod_curso),
  UNIQUE KEY uk_curso_nome (nome_curso)
) ENGINE=InnoDB;

-- tabela categoria
CREATE TABLE categoria (
  cod_categoria INT UNSIGNED NOT NULL AUTO_INCREMENT,
  descricao VARCHAR(100) NOT NULL,
  PRIMARY KEY (cod_categoria),
  UNIQUE KEY uk_categoria_desc (descricao)
) ENGINE=InnoDB;

-- tabela subcategoria
CREATE TABLE subcategoria (
  cod_categoria INT UNSIGNED NOT NULL,
  cod_subcategoria INT UNSIGNED NOT NULL,
  descricao VARCHAR(100) NOT NULL,
  PRIMARY KEY (cod_categoria, cod_subcategoria),
  UNIQUE KEY uk_subcat_desc (cod_categoria, descricao),
  CONSTRAINT fk_subcat_categoria FOREIGN KEY (cod_categoria) 
    REFERENCES categoria (cod_categoria) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela editora
CREATE TABLE editora (
  cod_editora INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(100) NOT NULL,
  PRIMARY KEY (cod_editora),
  UNIQUE KEY uk_editora_nome (nome)
) ENGINE=InnoDB;

-- tabela autor
CREATE TABLE autor (
  cod_autor INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL,
  nacionalidade VARCHAR(50) NOT NULL,
  PRIMARY KEY (cod_autor),
  UNIQUE KEY uk_autor_email (email)
) ENGINE=InnoDB;

-- tabela livro
CREATE TABLE livro (
  isbn CHAR(13)     NOT NULL,
  titulo VARCHAR(200) NOT NULL,
  ano_lancamento SMALLINT UNSIGNED NOT NULL,
  cod_editora INT UNSIGNED NOT NULL,
  cod_categoria INT UNSIGNED NOT NULL,
  cod_subcategoria INT UNSIGNED NOT NULL,
  qtd_exemplares INT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (isbn),
  KEY idx_livro_titulo (titulo),
  KEY idx_livro_ano (ano_lancamento),
  CONSTRAINT ck_livro_isbn CHECK (isbn REGEXP '^[0-9]{13}$'),
  CONSTRAINT fk_livro_editora FOREIGN KEY (cod_editora)
    REFERENCES editora (cod_editora) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_livro_subcategoria FOREIGN KEY (cod_categoria, cod_subcategoria)
    REFERENCES subcategoria (cod_categoria, cod_subcategoria)
    ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela exemplar
CREATE TABLE exemplar (
  isbn CHAR(13) NOT NULL,
  num_exemplar INT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (isbn, num_exemplar),
  CONSTRAINT fk_exemplar_livro FOREIGN KEY (isbn)
    REFERENCES livro (isbn) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela livro_autor
CREATE TABLE livro_autor (
  isbn CHAR(13) NOT NULL,
  cod_autor INT UNSIGNED NOT NULL,
  autor_principal TINYINT(1)   NOT NULL DEFAULT 0,
  PRIMARY KEY (isbn, cod_autor),
  KEY idx_la_autor (cod_autor),
  CONSTRAINT fk_la_livro FOREIGN KEY (isbn)
    REFERENCES livro (isbn) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_la_autor FOREIGN KEY (cod_autor)
    REFERENCES autor (cod_autor) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela tipo_usuario
CREATE TABLE tipo_usuario (
  tipo VARCHAR(12) NOT NULL,
  max_emprestimos TINYINT UNSIGNED NOT NULL,
  prazo_dias TINYINT UNSIGNED NOT NULL,
  multa_dia DECIMAL(5,2) NOT NULL,
  PRIMARY KEY (tipo),
  CONSTRAINT ck_tipo_usuario CHECK (max_emprestimos > 0 AND prazo_dias > 0 AND multa_dia >= 0)
) ENGINE=InnoDB;

-- tabela usuario
CREATE TABLE usuario (
  id_usuario INT UNSIGNED NOT NULL AUTO_INCREMENT,
  tipo VARCHAR(12) NOT NULL,
  nome VARCHAR(100) NOT NULL,
  endereco VARCHAR(200) NOT NULL,
  situacao ENUM('ATIVO','CANCELADO') NOT NULL DEFAULT 'ATIVO',
  data_cadastro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  data_cancelamento DATETIME NULL,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uk_usuario_tipo (id_usuario, tipo),
  KEY idx_usuario_nome (nome),
  CONSTRAINT fk_usuario_tipo FOREIGN KEY (tipo)
    REFERENCES tipo_usuario (tipo) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela telefone
CREATE TABLE telefone (
  id_usuario INT UNSIGNED NOT NULL,
  numero VARCHAR(20)  NOT NULL,
  PRIMARY KEY (id_usuario, numero),
  CONSTRAINT fk_tel_usuario FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- tabela aluno
CREATE TABLE aluno (
  id_usuario INT UNSIGNED NOT NULL,
  tipo VARCHAR(12) NOT NULL DEFAULT 'ALUNO',
  matricula VARCHAR(15) NOT NULL,
  cod_curso INT UNSIGNED NOT NULL,
  data_ingresso DATE NOT NULL,
  data_conclusao_prevista DATE NOT NULL,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uk_aluno_matricula (matricula),
  KEY idx_aluno_curso (cod_curso),
  CONSTRAINT ck_aluno_datas CHECK (data_conclusao_prevista >= data_ingresso),
  CONSTRAINT fk_aluno_usuario FOREIGN KEY (id_usuario, tipo)
    REFERENCES usuario (id_usuario, tipo) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_aluno_curso FOREIGN KEY (cod_curso)
    REFERENCES curso (cod_curso) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela professor
CREATE TABLE professor (
  id_usuario INT UNSIGNED NOT NULL,
  tipo VARCHAR(12) NOT NULL DEFAULT 'PROFESSOR',
  mat_siape VARCHAR(15) NOT NULL,
  cod_curso INT UNSIGNED NOT NULL,
  regime_trabalho  ENUM('20h','40h','DE') NOT NULL,
  data_contratacao DATE NOT NULL,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uk_prof_siape (mat_siape),
  KEY idx_prof_curso (cod_curso),
  CONSTRAINT fk_prof_usuario FOREIGN KEY (id_usuario, tipo)
    REFERENCES usuario (id_usuario, tipo) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_prof_curso FOREIGN KEY (cod_curso)
    REFERENCES curso (cod_curso) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela funcionario
CREATE TABLE funcionario (
  id_usuario INT UNSIGNED NOT NULL,
  tipo VARCHAR(12) NOT NULL DEFAULT 'FUNCIONARIO',
  matricula  VARCHAR(15) NOT NULL,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uk_func_matricula (matricula),
  CONSTRAINT fk_func_usuario FOREIGN KEY (id_usuario, tipo)
    REFERENCES usuario (id_usuario, tipo) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- tabela reserva
CREATE TABLE reserva (
  id_usuario INT UNSIGNED NOT NULL,
  isbn CHAR(13) NOT NULL,
  data_reserva DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_usuario, isbn, data_reserva),
  KEY idx_reserva_isbn (isbn),
  CONSTRAINT fk_reserva_usuario FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_reserva_livro FOREIGN KEY (isbn)
    REFERENCES livro (isbn) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- tabela emprestimo
CREATE TABLE emprestimo (
  id_emprestimo INT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_usuario INT UNSIGNED NOT NULL,
  data_emprestimo DATE NOT NULL,
  PRIMARY KEY (id_emprestimo),
  KEY idx_emp_usuario (id_usuario),
  CONSTRAINT fk_emp_usuario FOREIGN KEY (id_usuario)
    REFERENCES usuario (id_usuario) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- tabela item_emprestimo
CREATE TABLE item_emprestimo (
  id_emprestimo INT UNSIGNED NOT NULL,
  isbn CHAR(13) NOT NULL,
  num_exemplar INT UNSIGNED NOT NULL,
  data_prevista_devolucao DATE NOT NULL,
  data_devolucao DATE NULL,
  valor_multa DECIMAL(10,2) NULL,
  PRIMARY KEY (id_emprestimo, isbn, num_exemplar),
  KEY idx_item_exemplar (isbn, num_exemplar),
  CONSTRAINT fk_item_emprestimo FOREIGN KEY (id_emprestimo)
    REFERENCES emprestimo (id_emprestimo) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_item_exemplar FOREIGN KEY (isbn, num_exemplar)
    REFERENCES exemplar (isbn, num_exemplar) ON UPDATE RESTRICT ON DELETE RESTRICT
) ENGINE=InnoDB;