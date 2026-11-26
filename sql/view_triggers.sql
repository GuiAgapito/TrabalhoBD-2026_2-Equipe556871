-- Equipe 556871
-- Guilherme Agapito Lima 557609
-- Gustavo Paiva Aragão 556871
-- Vitória Emilly Santos Melo 557520

USE equipe556871;

-- views

CREATE OR REPLACE VIEW v_livros AS
SELECT l.isbn, l.titulo, l.ano_lancamento, c.descricao AS categoria, s.descricao AS subcategoria,
       ed.nome AS editora, l.qtd_exemplares,
       GROUP_CONCAT(a.nome ORDER BY la.autor_principal DESC, a.nome SEPARATOR ', ') AS autores
FROM livro l
JOIN editora ed ON ed.cod_editora = l.cod_editora
JOIN subcategoria s ON s.cod_categoria = l.cod_categoria AND s.cod_subcategoria = l.cod_subcategoria
JOIN categoria c ON c.cod_categoria = s.cod_categoria
LEFT JOIN livro_autor la ON la.isbn = l.isbn
LEFT JOIN autor a ON a.cod_autor = la.cod_autor
GROUP BY l.isbn, l.titulo, l.ano_lancamento, c.descricao, s.descricao, ed.nome, l.qtd_exemplares
ORDER BY c.descricao, s.descricao, l.titulo;

CREATE OR REPLACE VIEW v_livros_por_categoria AS
SELECT c.cod_categoria, c.descricao AS categoria, s.cod_subcategoria, s.descricao AS subcategoria,
       l.isbn, l.titulo, l.ano_lancamento, ed.nome AS editora, l.qtd_exemplares
FROM livro l
JOIN subcategoria s ON s.cod_categoria = l.cod_categoria AND s.cod_subcategoria = l.cod_subcategoria
JOIN categoria c ON c.cod_categoria = s.cod_categoria
JOIN editora ed ON ed.cod_editora = l.cod_editora
ORDER BY c.descricao, s.descricao, l.titulo;

CREATE OR REPLACE VIEW v_livros_por_editora AS
SELECT ed.cod_editora, ed.nome AS editora, l.isbn, l.titulo, l.ano_lancamento,
       c.descricao AS categoria, s.descricao AS subcategoria, l.qtd_exemplares
FROM livro l
JOIN editora ed ON ed.cod_editora = l.cod_editora
JOIN subcategoria s ON s.cod_categoria = l.cod_categoria AND s.cod_subcategoria = l.cod_subcategoria
JOIN categoria c ON c.cod_categoria = s.cod_categoria
ORDER BY ed.nome, l.titulo;

CREATE OR REPLACE VIEW v_livros_por_ano AS
SELECT l.ano_lancamento, l.isbn, l.titulo, ed.nome AS editora,
       c.descricao AS categoria, s.descricao AS subcategoria, l.qtd_exemplares
FROM livro l
JOIN editora ed ON ed.cod_editora = l.cod_editora
JOIN subcategoria s ON s.cod_categoria = l.cod_categoria AND s.cod_subcategoria = l.cod_subcategoria
JOIN categoria c ON c.cod_categoria = s.cod_categoria
ORDER BY l.ano_lancamento, l.titulo;

CREATE OR REPLACE VIEW v_livros_por_autor AS
SELECT a.nome AS autor, a.nacionalidade, COUNT(la.isbn) AS qtd_livros,
       GROUP_CONCAT(l.titulo ORDER BY l.titulo SEPARATOR ' | ') AS titulos
FROM autor a
LEFT JOIN livro_autor la ON la.cod_autor = a.cod_autor
LEFT JOIN livro l ON l.isbn = la.isbn
GROUP BY a.cod_autor, a.nome, a.nacionalidade
ORDER BY a.nome;

CREATE OR REPLACE VIEW v_professores_curso AS
SELECT c.cod_curso, c.nome_curso, u.nome AS professor, p.mat_siape, p.regime_trabalho, p.data_contratacao
FROM professor p
JOIN usuario u ON u.id_usuario = p.id_usuario
JOIN curso c ON c.cod_curso = p.cod_curso
ORDER BY c.nome_curso, u.nome;

CREATE OR REPLACE VIEW v_reservas_livro AS
SELECT l.isbn, l.titulo, u.id_usuario, u.nome AS usuario, u.tipo, r.data_reserva
FROM reserva r
JOIN livro l ON l.isbn = r.isbn
JOIN usuario u ON u.id_usuario = r.id_usuario
ORDER BY l.titulo, r.data_reserva;

CREATE OR REPLACE VIEW v_disponibilidade AS
SELECT l.isbn, l.titulo, l.qtd_exemplares,
       (SELECT COUNT(*) FROM item_emprestimo i WHERE i.isbn = l.isbn AND i.data_devolucao IS NULL) AS emprestados,
       l.qtd_exemplares - (SELECT COUNT(*) FROM item_emprestimo i WHERE i.isbn = l.isbn AND i.data_devolucao IS NULL) AS disponiveis
FROM livro l
ORDER BY l.titulo;

CREATE OR REPLACE VIEW v_emprestimos AS
SELECT e.id_emprestimo, e.id_usuario, u.nome AS usuario, u.tipo, e.data_emprestimo,
       i.isbn, i.num_exemplar, l.titulo, i.data_prevista_devolucao, i.data_devolucao, i.valor_multa,
       CASE WHEN i.data_devolucao IS NOT NULL THEN 'DEVOLVIDO'
            WHEN CURDATE() > i.data_prevista_devolucao THEN 'ATRASADO'
            ELSE 'EM ABERTO' END AS situacao
FROM emprestimo e
JOIN usuario u ON u.id_usuario = e.id_usuario
JOIN item_emprestimo i ON i.id_emprestimo = e.id_emprestimo
JOIN livro l ON l.isbn = i.isbn
ORDER BY u.nome, e.data_emprestimo;

-- triggers

DELIMITER $$

-- bloqueia cadastro de aluno se a data de conclusao prevista ja foi atingida
CREATE TRIGGER trg_aluno_bi BEFORE INSERT ON aluno FOR EACH ROW
BEGIN
  IF NEW.data_conclusao_prevista <= CURDATE() THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Cadastro negado: data de conclusão prevista já atingida.';
  END IF;
END$$

-- gera numeracao sequencial do exemplar dentro do livro quando num_exemplar = 0
CREATE TRIGGER trg_exemplar_bi BEFORE INSERT ON exemplar FOR EACH ROW
BEGIN
  IF NEW.num_exemplar = 0 THEN
    SET NEW.num_exemplar = (SELECT COALESCE(MAX(num_exemplar), 0) + 1 FROM exemplar WHERE isbn = NEW.isbn);
  END IF;
END$$

-- mantem qtd_exemplares igual ao total de registros na tabela exemplar
CREATE TRIGGER trg_exemplar_ai AFTER INSERT ON exemplar FOR EACH ROW
  UPDATE livro SET qtd_exemplares = (SELECT COUNT(*) FROM exemplar WHERE isbn = NEW.isbn) WHERE isbn = NEW.isbn$$

CREATE TRIGGER trg_exemplar_ad AFTER DELETE ON exemplar FOR EACH ROW
  UPDATE livro SET qtd_exemplares = (SELECT COUNT(*) FROM exemplar WHERE isbn = OLD.isbn) WHERE isbn = OLD.isbn$$

-- preenche ou limpa data_cancelamento conforme alteracao da situacao do usuario
CREATE TRIGGER trg_usuario_bu BEFORE UPDATE ON usuario FOR EACH ROW
BEGIN
  IF NEW.situacao = 'CANCELADO' AND OLD.situacao = 'ATIVO' THEN
    SET NEW.data_cancelamento = NOW();
  ELSEIF NEW.situacao = 'ATIVO' AND OLD.situacao = 'CANCELADO' THEN
    SET NEW.data_cancelamento = NULL;
  END IF;
END$$

-- impede reserva por usuario com cadastro cancelado
CREATE TRIGGER trg_reserva_bi BEFORE INSERT ON reserva FOR EACH ROW
BEGIN
  IF (SELECT situacao FROM usuario WHERE id_usuario = NEW.id_usuario) <> 'ATIVO' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Usuário com cadastro cancelado não pode fazer reservas.';
  END IF;
END$$

-- impede emprestimo por usuario com cadastro cancelado
CREATE TRIGGER trg_emprestimo_bi BEFORE INSERT ON emprestimo FOR EACH ROW
BEGIN
  IF (SELECT situacao FROM usuario WHERE id_usuario = NEW.id_usuario) <> 'ATIVO' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Usuário com cadastro cancelado não pode fazer empréstimos.';
  END IF;
END$$

-- valida limite de livros por perfil, disponibilidade do exemplar e prazo de devolucao
CREATE TRIGGER trg_item_bi BEFORE INSERT ON item_emprestimo FOR EACH ROW
BEGIN
  DECLARE v_user INT UNSIGNED;
  DECLARE v_max INT;
  DECLARE v_prazo INT;
  DECLARE v_data_emp DATE;
  DECLARE v_abertos INT;

  SELECT e.id_usuario, e.data_emprestimo, t.max_emprestimos, t.prazo_dias
    INTO v_user, v_data_emp, v_max, v_prazo
    FROM emprestimo e
    JOIN usuario u ON u.id_usuario = e.id_usuario
    JOIN tipo_usuario t ON t.tipo = u.tipo
   WHERE e.id_emprestimo = NEW.id_emprestimo;

  SELECT COUNT(*) INTO v_abertos
    FROM item_emprestimo i
    JOIN emprestimo e ON e.id_emprestimo = i.id_emprestimo
   WHERE e.id_usuario = v_user AND i.data_devolucao IS NULL;

  IF v_abertos >= v_max THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Limite de livros emprestados para este tipo de usuário atingido.';
  END IF;

  IF EXISTS (
    SELECT 1 FROM item_emprestimo
     WHERE isbn = NEW.isbn AND num_exemplar = NEW.num_exemplar AND data_devolucao IS NULL
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Este exemplar já está emprestado.';
  END IF;

  IF NEW.data_prevista_devolucao < v_data_emp OR NEW.data_prevista_devolucao > DATE_ADD(v_data_emp, INTERVAL v_prazo DAY) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data prevista de devolução fora do prazo permitido para este perfil.';
  END IF;
END$$

-- valida data de devolucao e calcula multa por atraso conforme o perfil do usuario
CREATE TRIGGER trg_item_bu BEFORE UPDATE ON item_emprestimo FOR EACH ROW
BEGIN
  DECLARE v_multa DECIMAL(10,2);
  DECLARE v_data_emp DATE;

  IF NEW.data_devolucao IS NOT NULL AND OLD.data_devolucao IS NULL THEN
    SELECT e.data_emprestimo, t.multa_dia
      INTO v_data_emp, v_multa
      FROM emprestimo e
      JOIN usuario u ON u.id_usuario = e.id_usuario
      JOIN tipo_usuario t ON t.tipo = u.tipo
     WHERE e.id_emprestimo = NEW.id_emprestimo;

    IF NEW.data_devolucao < v_data_emp THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data de devolução anterior à data do empréstimo.';
    END IF;

    SET NEW.valor_multa = GREATEST(DATEDIFF(NEW.data_devolucao, NEW.data_prevista_devolucao), 0) * v_multa;
  END IF;
END$$

DELIMITER ;

-- usuarios e permissoes do banco

DROP USER IF EXISTS 'Admin'@'localhost';
DROP USER IF EXISTS 'bibliotecario'@'localhost';
DROP USER IF EXISTS 'leitor'@'localhost';

CREATE USER 'Admin'@'localhost' IDENTIFIED BY 'Root';
GRANT ALL PRIVILEGES ON equipe556871.* TO 'Admin'@'localhost';

CREATE USER 'bibliotecario'@'localhost' IDENTIFIED BY 'Bib@12345';
GRANT SELECT ON equipe556871.* TO 'bibliotecario'@'localhost';
GRANT INSERT, UPDATE ON equipe556871.emprestimo TO 'bibliotecario'@'localhost';
GRANT INSERT, UPDATE ON equipe556871.item_emprestimo TO 'bibliotecario'@'localhost';
GRANT INSERT, DELETE ON equipe556871.reserva TO 'bibliotecario'@'localhost';

CREATE USER 'leitor'@'localhost' IDENTIFIED BY 'Leitor@12345';
GRANT SELECT ON equipe556871.v_livros TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_livros_por_categoria TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_livros_por_editora TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_livros_por_ano TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_livros_por_autor TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_disponibilidade TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_emprestimos TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.v_reservas_livro TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.categoria TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.subcategoria TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.editora TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.autor TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.curso TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.usuario TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.aluno TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.professor TO 'leitor'@'localhost';
GRANT SELECT ON equipe556871.funcionario TO 'leitor'@'localhost';
GRANT INSERT ON equipe556871.reserva TO 'leitor'@'localhost';

FLUSH PRIVILEGES;