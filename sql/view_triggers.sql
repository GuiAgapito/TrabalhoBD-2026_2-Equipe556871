-- Equipe 556871
-- Guilherme Agapito Lima 557609
-- Gustavo Paiva Aragão 556871
-- Vitória Emilly Santos Melo 557520

USE equipe556871;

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
 
CREATE OR REPLACE VIEW v_livros_por_subcategoria AS
SELECT c.descricao AS categoria, s.descricao AS subcategoria,
       l.isbn, l.titulo, l.ano_lancamento, ed.nome AS editora, l.qtd_exemplares
FROM livro l
JOIN subcategoria s ON s.cod_categoria = l.cod_categoria AND s.cod_subcategoria = l.cod_subcategoria
JOIN categoria c ON c.cod_categoria = s.cod_categoria
JOIN editora ed ON ed.cod_editora = l.cod_editora
ORDER BY s.descricao, c.descricao, l.titulo;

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
SELECT a.nome AS autor, a.nacionalidade, l.isbn, l.titulo, l.ano_lancamento,
       ed.nome AS editora, IF(la.autor_principal = 1, 'Sim', 'Não') AS autor_principal
FROM autor a
JOIN livro_autor la ON la.cod_autor = a.cod_autor
JOIN livro l ON l.isbn = la.isbn
JOIN editora ed ON ed.cod_editora = l.cod_editora
ORDER BY a.nome, l.titulo;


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
            ELSE 'EM ABERTO' END AS situacao,
       CASE WHEN i.data_devolucao IS NULL AND CURDATE() > i.data_prevista_devolucao
            THEN DATEDIFF(CURDATE(), i.data_prevista_devolucao) * t.multa_dia END AS multa_estimada
FROM emprestimo e
JOIN usuario u ON u.id_usuario = e.id_usuario
JOIN tipo_usuario t ON t.tipo = u.tipo
JOIN item_emprestimo i ON i.id_emprestimo = e.id_emprestimo
JOIN livro l ON l.isbn = i.isbn
ORDER BY u.nome, e.data_emprestimo;

-- Cadastro completo dos usuários
CREATE OR REPLACE VIEW v_usuarios AS
SELECT u.id_usuario, u.tipo, u.nome,
       COALESCE(a.matricula, p.mat_siape, f.matricula) AS identificacao,
       c.cod_curso, c.nome_curso AS curso, u.endereco,
       (SELECT GROUP_CONCAT(t.numero ORDER BY t.numero SEPARATOR '; ')
          FROM telefone t WHERE t.id_usuario = u.id_usuario) AS telefones,
       a.data_ingresso, a.data_conclusao_prevista, p.regime_trabalho, p.data_contratacao,
       u.situacao, u.data_cadastro, u.data_cancelamento
FROM usuario u
LEFT JOIN aluno a ON a.id_usuario = u.id_usuario
LEFT JOIN professor p ON p.id_usuario = u.id_usuario
LEFT JOIN funcionario f ON f.id_usuario = u.id_usuario
LEFT JOIN curso c ON c.cod_curso = COALESCE(a.cod_curso, p.cod_curso)
ORDER BY u.nome;


CREATE OR REPLACE VIEW v_meu_cadastro AS
SELECT * FROM v_usuarios
WHERE identificacao = SUBSTRING_INDEX(USER(), '@', 1);

CREATE OR REPLACE VIEW v_meus_emprestimos AS
SELECT e.id_emprestimo, e.data_emprestimo, l.titulo, i.isbn, i.num_exemplar,
       i.data_prevista_devolucao, i.data_devolucao, i.valor_multa,
       CASE WHEN i.data_devolucao IS NOT NULL THEN 'DEVOLVIDO'
            WHEN CURDATE() > i.data_prevista_devolucao THEN 'ATRASADO'
            ELSE 'EM ABERTO' END AS situacao,
       CASE WHEN i.data_devolucao IS NULL AND CURDATE() > i.data_prevista_devolucao
            THEN DATEDIFF(CURDATE(), i.data_prevista_devolucao) * t.multa_dia END AS multa_estimada
FROM v_meu_cadastro m
JOIN tipo_usuario t ON t.tipo = m.tipo
JOIN emprestimo e ON e.id_usuario = m.id_usuario
JOIN item_emprestimo i ON i.id_emprestimo = e.id_emprestimo
JOIN livro l ON l.isbn = i.isbn
ORDER BY e.data_emprestimo DESC, e.id_emprestimo DESC, l.titulo;

CREATE OR REPLACE VIEW v_minhas_reservas AS
SELECT r.isbn, l.titulo, r.data_reserva
FROM v_meu_cadastro m
JOIN reserva r ON r.id_usuario = m.id_usuario
JOIN livro l ON l.isbn = r.isbn
ORDER BY r.data_reserva DESC;

-- GATILHOS (TRIGGERS)
DELIMITER $$

DROP TRIGGER IF EXISTS trg_livro_bi$$
DROP TRIGGER IF EXISTS trg_livro_bu$$
DROP TRIGGER IF EXISTS trg_livro_autor_bi$$
DROP TRIGGER IF EXISTS trg_livro_autor_bu$$
DROP TRIGGER IF EXISTS trg_aluno_bi$$
DROP TRIGGER IF EXISTS trg_professor_bi$$
DROP TRIGGER IF EXISTS trg_funcionario_bi$$
DROP TRIGGER IF EXISTS trg_exemplar_bi$$
DROP TRIGGER IF EXISTS trg_exemplar_ai$$
DROP TRIGGER IF EXISTS trg_exemplar_ad$$
DROP TRIGGER IF EXISTS trg_usuario_bu$$
DROP TRIGGER IF EXISTS trg_reserva_bi$$
DROP TRIGGER IF EXISTS trg_emprestimo_bi$$
DROP TRIGGER IF EXISTS trg_item_bi$$
DROP TRIGGER IF EXISTS trg_item_bu$$

CREATE TRIGGER trg_livro_bi BEFORE INSERT ON livro FOR EACH ROW
BEGIN
  SET NEW.qtd_exemplares = 0;
END$$

CREATE TRIGGER trg_livro_bu BEFORE UPDATE ON livro FOR EACH ROW
BEGIN
  SET NEW.qtd_exemplares = (SELECT COUNT(*) FROM exemplar WHERE isbn = OLD.isbn);
END$$

CREATE TRIGGER trg_livro_autor_bi BEFORE INSERT ON livro_autor FOR EACH ROW
BEGIN
  IF NEW.autor_principal = 1 AND EXISTS (
       SELECT 1 FROM livro_autor WHERE isbn = NEW.isbn AND autor_principal = 1) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Este livro já possui um autor principal.';
  END IF;
END$$

CREATE TRIGGER trg_livro_autor_bu BEFORE UPDATE ON livro_autor FOR EACH ROW
BEGIN
  IF NEW.autor_principal = 1 AND EXISTS (
       SELECT 1 FROM livro_autor
        WHERE isbn = NEW.isbn AND autor_principal = 1
          AND NOT (isbn = OLD.isbn AND cod_autor = OLD.cod_autor)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Este livro já possui um autor principal.';
  END IF;
END$$


CREATE TRIGGER trg_aluno_bi BEFORE INSERT ON aluno FOR EACH ROW
BEGIN
  SET NEW.tipo = 'ALUNO';
  IF NEW.data_conclusao_prevista <= CURDATE() THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Cadastro negado: data de conclusão prevista já atingida.';
  END IF;
  IF EXISTS (SELECT 1 FROM professor WHERE mat_siape = NEW.matricula)
     OR EXISTS (SELECT 1 FROM funcionario WHERE matricula = NEW.matricula) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Matrícula já utilizada por outro usuário.';
  END IF;
END$$

CREATE TRIGGER trg_professor_bi BEFORE INSERT ON professor FOR EACH ROW
BEGIN
  SET NEW.tipo = 'PROFESSOR';
  IF EXISTS (SELECT 1 FROM aluno WHERE matricula = NEW.mat_siape)
     OR EXISTS (SELECT 1 FROM funcionario WHERE matricula = NEW.mat_siape) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'SIAPE já utilizado por outro usuário.';
  END IF;
END$$

CREATE TRIGGER trg_funcionario_bi BEFORE INSERT ON funcionario FOR EACH ROW
BEGIN
  SET NEW.tipo = 'FUNCIONARIO';
  IF EXISTS (SELECT 1 FROM aluno WHERE matricula = NEW.matricula)
     OR EXISTS (SELECT 1 FROM professor WHERE mat_siape = NEW.matricula) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Matrícula já utilizada por outro usuário.';
  END IF;
END$$


CREATE TRIGGER trg_exemplar_bi BEFORE INSERT ON exemplar FOR EACH ROW
BEGIN
  IF NEW.num_exemplar = 0 THEN
    SET NEW.num_exemplar = (SELECT COALESCE(MAX(num_exemplar), 0) + 1 FROM exemplar WHERE isbn = NEW.isbn);
  END IF;
END$$


CREATE TRIGGER trg_exemplar_ai AFTER INSERT ON exemplar FOR EACH ROW
  UPDATE livro SET qtd_exemplares = (SELECT COUNT(*) FROM exemplar WHERE isbn = NEW.isbn) WHERE isbn = NEW.isbn$$

CREATE TRIGGER trg_exemplar_ad AFTER DELETE ON exemplar FOR EACH ROW
  UPDATE livro SET qtd_exemplares = (SELECT COUNT(*) FROM exemplar WHERE isbn = OLD.isbn) WHERE isbn = OLD.isbn$$


CREATE TRIGGER trg_usuario_bu BEFORE UPDATE ON usuario FOR EACH ROW
BEGIN
  IF NEW.situacao = 'CANCELADO' AND OLD.situacao = 'ATIVO' THEN
    SET NEW.data_cancelamento = NOW();
  ELSEIF NEW.situacao = 'ATIVO' AND OLD.situacao = 'CANCELADO' THEN
    SET NEW.data_cancelamento = NULL;
  END IF;
END$$


CREATE TRIGGER trg_reserva_bi BEFORE INSERT ON reserva FOR EACH ROW
BEGIN
  IF (SELECT situacao FROM usuario WHERE id_usuario = NEW.id_usuario) <> 'ATIVO' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Usuário com cadastro cancelado não pode fazer reservas.';
  END IF;
END$$


CREATE TRIGGER trg_emprestimo_bi BEFORE INSERT ON emprestimo FOR EACH ROW
BEGIN
  IF (SELECT situacao FROM usuario WHERE id_usuario = NEW.id_usuario) <> 'ATIVO' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Usuário com cadastro cancelado não pode fazer empréstimos.';
  END IF;
END$$


CREATE TRIGGER trg_item_bi BEFORE INSERT ON item_emprestimo FOR EACH ROW
BEGIN
  DECLARE v_user INT UNSIGNED;
  DECLARE v_max INT;
  DECLARE v_prazo INT;
  DECLARE v_multa DECIMAL(5,2);
  DECLARE v_data_emp DATE;
  DECLARE v_abertos INT;

  SELECT e.id_usuario, e.data_emprestimo, t.max_emprestimos, t.prazo_dias, t.multa_dia
    INTO v_user, v_data_emp, v_max, v_prazo, v_multa
    FROM emprestimo e
    JOIN usuario u ON u.id_usuario = e.id_usuario
    JOIN tipo_usuario t ON t.tipo = u.tipo
   WHERE e.id_emprestimo = NEW.id_emprestimo;

  IF NEW.data_prevista_devolucao < v_data_emp OR NEW.data_prevista_devolucao > DATE_ADD(v_data_emp, INTERVAL v_prazo DAY) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data prevista de devolução fora do prazo permitido para este perfil.';
  END IF;

  IF NEW.data_devolucao IS NULL THEN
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

    SET NEW.valor_multa = NULL;
  ELSE
    IF NEW.data_devolucao < v_data_emp THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data de devolução anterior à data do empréstimo.';
    END IF;
    SET NEW.valor_multa = GREATEST(DATEDIFF(NEW.data_devolucao, NEW.data_prevista_devolucao), 0) * v_multa;
  END IF;
END$$

CREATE TRIGGER trg_item_bu BEFORE UPDATE ON item_emprestimo FOR EACH ROW
BEGIN
  DECLARE v_multa DECIMAL(5,2);
  DECLARE v_prazo INT;
  DECLARE v_data_emp DATE;

  SELECT e.data_emprestimo, t.prazo_dias, t.multa_dia
    INTO v_data_emp, v_prazo, v_multa
    FROM emprestimo e
    JOIN usuario u ON u.id_usuario = e.id_usuario
    JOIN tipo_usuario t ON t.tipo = u.tipo
   WHERE e.id_emprestimo = NEW.id_emprestimo;

  IF NEW.data_prevista_devolucao <> OLD.data_prevista_devolucao
     AND (NEW.data_prevista_devolucao < v_data_emp
          OR NEW.data_prevista_devolucao > DATE_ADD(v_data_emp, INTERVAL v_prazo DAY)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data prevista de devolução fora do prazo permitido para este perfil.';
  END IF;

  IF NEW.data_devolucao IS NULL THEN
    IF OLD.data_devolucao IS NOT NULL AND EXISTS (
         SELECT 1 FROM item_emprestimo
          WHERE isbn = NEW.isbn AND num_exemplar = NEW.num_exemplar
            AND data_devolucao IS NULL AND id_emprestimo <> NEW.id_emprestimo) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Este exemplar já está emprestado em outro empréstimo.';
    END IF;
    SET NEW.valor_multa = NULL;
  ELSE
    IF NEW.data_devolucao < v_data_emp THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Data de devolução anterior à data do empréstimo.';
    END IF;
    SET NEW.valor_multa = GREATEST(DATEDIFF(NEW.data_devolucao, NEW.data_prevista_devolucao), 0) * v_multa;
  END IF;
END$$


-- PROCEDURES

DROP PROCEDURE IF EXISTS sp_reservar$$
DROP PROCEDURE IF EXISTS sp_cancelar_meu_cadastro$$
DROP PROCEDURE IF EXISTS sp_criar_login$$
DROP PROCEDURE IF EXISTS sp_excluir_usuario$$
DROP PROCEDURE IF EXISTS sp_criar_logins_leitores$$


CREATE PROCEDURE sp_reservar(IN p_isbn CHAR(13))
BEGIN
  DECLARE v_id INT UNSIGNED;

  SELECT id_usuario INTO v_id FROM v_meu_cadastro LIMIT 1;
  IF v_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Seu login não está associado a um usuário da biblioteca.';
  END IF;

  INSERT INTO reserva (id_usuario, isbn, data_reserva) VALUES (v_id, p_isbn, NOW());
END$$


CREATE PROCEDURE sp_cancelar_meu_cadastro()
BEGIN
  DECLARE v_id INT UNSIGNED;
  DECLARE v_situacao VARCHAR(10);

  SELECT id_usuario, situacao INTO v_id, v_situacao FROM v_meu_cadastro LIMIT 1;
  IF v_id IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Seu login não está associado a um usuário da biblioteca.';
  END IF;
  IF v_situacao = 'CANCELADO' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Seu cadastro já está cancelado.';
  END IF;
  IF EXISTS (SELECT 1 FROM emprestimo e
               JOIN item_emprestimo i ON i.id_emprestimo = e.id_emprestimo
              WHERE e.id_usuario = v_id AND i.data_devolucao IS NULL) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Devolva os livros emprestados antes de cancelar o cadastro.';
  END IF;

  UPDATE usuario SET situacao = 'CANCELADO' WHERE id_usuario = v_id;
END$$


CREATE PROCEDURE sp_criar_login(IN p_id_usuario INT UNSIGNED, IN p_senha VARCHAR(60))
BEGIN
  DECLARE v_login VARCHAR(15);
  DECLARE v_conta VARCHAR(100);
  DECLARE v_lista VARCHAR(600);
  DECLARE v_obj VARCHAR(64);

  SELECT identificacao INTO v_login FROM v_usuarios WHERE id_usuario = p_id_usuario LIMIT 1;
  IF v_login IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Usuário inexistente ou sem matrícula/SIAPE cadastrada.';
  END IF;
  IF v_login IN ('Admin', 'bibliotecario', 'root') OR v_login LIKE 'mysql.%' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Esta matrícula/SIAPE coincide com um login reservado do sistema.';
  END IF;
  IF p_senha IS NULL OR CHAR_LENGTH(p_senha) < 4 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A senha deve ter pelo menos 4 caracteres.';
  END IF;

  SET v_conta = CONCAT(QUOTE(v_login), '@''%''');

  SET @sp_sql = CONCAT('DROP USER IF EXISTS ', v_conta);
  PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;

  SET @sp_sql = CONCAT('CREATE USER ', v_conta, ' IDENTIFIED BY ', QUOTE(p_senha));
  PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;

  SET v_lista = CONCAT('v_livros,v_livros_por_categoria,v_livros_por_subcategoria,',
                       'v_livros_por_editora,v_livros_por_ano,v_livros_por_autor,',
                       'v_disponibilidade,v_meu_cadastro,v_meus_emprestimos,v_minhas_reservas,');
  WHILE LOCATE(',', v_lista) > 0 DO
    SET v_obj = SUBSTRING_INDEX(v_lista, ',', 1);
    SET v_lista = SUBSTRING(v_lista, LOCATE(',', v_lista) + 1);
    SET @sp_sql = CONCAT('GRANT SELECT ON equipe556871.', v_obj, ' TO ', v_conta);
    PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;
  END WHILE;

  SET @sp_sql = CONCAT('GRANT EXECUTE ON PROCEDURE equipe556871.sp_reservar TO ', v_conta);
  PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;
  SET @sp_sql = CONCAT('GRANT EXECUTE ON PROCEDURE equipe556871.sp_cancelar_meu_cadastro TO ', v_conta);
  PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;
END$$


CREATE PROCEDURE sp_excluir_usuario(IN p_id_usuario INT UNSIGNED)
BEGIN
  DECLARE v_login VARCHAR(15);

  SELECT identificacao INTO v_login FROM v_usuarios WHERE id_usuario = p_id_usuario LIMIT 1;

  DELETE FROM usuario WHERE id_usuario = p_id_usuario;

  IF v_login IS NOT NULL AND v_login NOT IN ('Admin', 'bibliotecario', 'root') AND v_login NOT LIKE 'mysql.%' THEN
    SET @sp_sql = CONCAT('DROP USER IF EXISTS ', QUOTE(v_login), '@''%''');
    PREPARE st FROM @sp_sql; EXECUTE st; DEALLOCATE PREPARE st;
  END IF;
END$$

-- Senha: Leitor@123
CREATE PROCEDURE sp_criar_logins_leitores()
BEGIN
  DECLARE v_fim INT DEFAULT 0;
  DECLARE v_id INT UNSIGNED;
  DECLARE cur CURSOR FOR SELECT id_usuario FROM v_usuarios WHERE identificacao IS NOT NULL ORDER BY id_usuario;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_fim = 1;

  OPEN cur;
  lp: LOOP
    FETCH cur INTO v_id;
    IF v_fim = 1 THEN
      LEAVE lp;
    END IF;
    CALL sp_criar_login(v_id, 'Leitor@123');
  END LOOP;
  CLOSE cur;
END$$

DELIMITER ;

DROP USER IF EXISTS 'Admin'@'localhost';
DROP USER IF EXISTS 'bibliotecario'@'localhost';
DROP USER IF EXISTS 'leitor'@'localhost';
DROP USER IF EXISTS 'Admin'@'%';
DROP USER IF EXISTS 'bibliotecario'@'%';

-- ADMINISTRADOR (login: Admin / senha: Root):
CREATE USER 'Admin'@'%' IDENTIFIED BY 'Root';
GRANT ALL PRIVILEGES ON equipe556871.* TO 'Admin'@'%';

-- BIBLIOTECÁRIO (login: bibliotecario / senha: Bib@12345):
CREATE USER 'bibliotecario'@'%' IDENTIFIED BY 'Bib@12345';
GRANT SELECT ON equipe556871.* TO 'bibliotecario'@'%';
GRANT INSERT, UPDATE ON equipe556871.emprestimo TO 'bibliotecario'@'%';
GRANT INSERT, UPDATE ON equipe556871.item_emprestimo TO 'bibliotecario'@'%';

-- USUÁRIO (leitor): (login = matrícula/SIAPE),
--    Senha inicial dos usuários do povoamento: Leitor@123
CALL sp_criar_logins_leitores();
