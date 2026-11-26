-- Equipe 556871
-- Guilherme Agapito Lima 557609
-- Gustavo Paiva Aragão 556871
-- Vitória Emilly Santos Melo 557520

-- Povoamento do banco 
USE equipe556871;

-- tipos de usuario
INSERT INTO tipo_usuario (tipo, max_emprestimos, prazo_dias, multa_dia) VALUES
 ('ALUNO', 3, 15, 1.00),
 ('FUNCIONARIO', 4, 21, 1.50),
 ('PROFESSOR', 5, 30, 2.00);

-- cursos
INSERT INTO curso (cod_curso, nome_curso) VALUES
 (1, 'Engenharia da Computação'),
 (2, 'Engenharia Elétrica'),
 (3, 'Economia'),
 (4, 'Finanças');

-- categorias e subcategorias
INSERT INTO categoria (cod_categoria, descricao) VALUES
 (1, 'Computação'), (2, 'Engenharia'), (3, 'Matemática'), (4, 'Literatura');

INSERT INTO subcategoria (cod_categoria, cod_subcategoria, descricao) VALUES
 (1, 1, 'Banco de Dados'),
 (1, 2, 'Engenharia de Software'),
 (1, 3, 'Redes de Computadores'),
 (1, 4, 'Algoritmos e Estruturas de Dados'),
 (1, 5, 'Sistemas Operacionais'),
 (2, 1, 'Circuitos Elétricos'),
 (2, 2, 'Eletrônica'),
 (3, 1, 'Cálculo'),
 (3, 2, 'Álgebra Linear'),
 (4, 1, 'Romance'),
 (4, 2, 'Contos');

-- editoras
INSERT INTO editora (cod_editora, nome) VALUES
 (1, 'Pearson'), (2, 'Elsevier'), (3, 'Bookman'), (4, 'Cengage'), (5, 'Companhia das Letras');

-- autores
INSERT INTO autor (cod_autor, nome, email, nacionalidade) VALUES
 (1,  'Ramez Elmasri', 'ramez.elmasri@exemplo.com', 'Estadunidense'),
 (2,  'Shamkant B. Navathe', 'shamkant.navathe@exemplo.com', 'Indiana'),
 (3,  'Abraham Silberschatz', 'abraham.silberschatz@exemplo.com','Estadunidense'),
 (4,  'Henry F. Korth', 'henry.korth@exemplo.com', 'Estadunidense'),
 (5,  'S. Sudarshan', 's.sudarshan@exemplo.com', 'Indiana'),
 (6,  'Ian Sommerville', 'ian.sommerville@exemplo.com', 'Britânica'),
 (7,  'Andrew S. Tanenbaum', 'andrew.tanenbaum@exemplo.com', 'Holandesa'),
 (8,  'David J. Wetherall', 'david.wetherall@exemplo.com', 'Britânica'),
 (9,  'Thomas H. Cormen', 'thomas.cormen@exemplo.com', 'Estadunidense'),
 (10, 'Charles E. Leiserson', 'charles.leiserson@exemplo.com', 'Estadunidense'),
 (11, 'Ronald L. Rivest', 'ronald.rivest@exemplo.com', 'Estadunidense'),
 (12, 'Clifford Stein', 'clifford.stein@exemplo.com', 'Estadunidense'),
 (13, 'Herbert Bos', 'herbert.bos@exemplo.com', 'Holandesa'),
 (14, 'Matthew N. O. Sadiku', 'matthew.sadiku@exemplo.com', 'Nigeriana'),
 (15, 'Charles K. Alexander', 'charles.alexander@exemplo.com', 'Estadunidense'),
 (16, 'James Stewart', 'james.stewart@exemplo.com', 'Canadense'),
 (17, 'Howard Anton', 'howard.anton@exemplo.com', 'Estadunidense'),
 (18, 'Chris Rorres', 'chris.rorres@exemplo.com', 'Estadunidense'),
 (19, 'Machado de Assis', 'machado.assis@exemplo.com', 'Brasileira'),
 (20, 'Graciliano Ramos', 'graciliano.ramos@exemplo.com', 'Brasileira');

-- livros
INSERT INTO livro (isbn, titulo, ano_lancamento, cod_editora, cod_categoria, cod_subcategoria, qtd_exemplares) VALUES
 ('9788543025001', 'Sistemas de Banco de Dados',            2018, 1, 1, 1, 3),
 ('9788535245356', 'Sistema de Banco de Dados',             2020, 2, 1, 1, 3),
 ('9788543024974', 'Engenharia de Software',                2019, 1, 1, 2, 2),
 ('9788543025278', 'Redes de Computadores',                 2021, 1, 1, 3, 2),
 ('9788535236996', 'Algoritmos: Teoria e Prática',          2012, 2, 1, 4, 2),
 ('9788543024608', 'Sistemas Operacionais Modernos',        2015, 1, 1, 5, 2),
 ('9788580551723', 'Fundamentos de Circuitos Elétricos',    2013, 3, 2, 1, 2),
 ('9788522112586', 'Cálculo - Volume 1',                    2016, 4, 3, 1, 3),
 ('9788582602249', 'Álgebra Linear com Aplicações',         2012, 3, 3, 2, 2),
 ('9788535911664', 'Dom Casmurro',                          1899, 5, 4, 1, 2),
 ('9788535911671', 'Memórias Póstumas de Brás Cubas',       1881, 5, 4, 1, 2),
 ('9788501019141', 'Vidas Secas',                           1938, 5, 4, 1, 1);

-- autores dos livros
INSERT INTO livro_autor (isbn, cod_autor, autor_principal) VALUES
 ('9788543025001', 1, 1), ('9788543025001', 2, 0),
 ('9788535245356', 3, 1), ('9788535245356', 4, 0), ('9788535245356', 5, 0),
 ('9788543024974', 6, 1),
 ('9788543025278', 7, 1), ('9788543025278', 8, 0),
 ('9788535236996', 9, 1), ('9788535236996', 10, 0), ('9788535236996', 11, 0), ('9788535236996', 12, 0),
 ('9788543024608', 7, 1), ('9788543024608', 13, 0),
 ('9788580551723', 14, 1), ('9788580551723', 15, 0),
 ('9788522112586', 16, 1),
 ('9788582602249', 17, 1), ('9788582602249', 18, 0),
 ('9788535911664', 19, 1),
 ('9788535911671', 19, 1),
 ('9788501019141', 20, 1);

-- exemplares 
INSERT INTO exemplar (isbn, num_exemplar) VALUES 
 ('9788543025001', 1), ('9788543025001', 2), ('9788543025001', 3), 
 ('9788535245356', 1), ('9788535245356', 2), ('9788535245356', 3), 
 ('9788543024974', 1), ('9788543024974', 2), 
 ('9788543025278', 1), ('9788543025278', 2), 
 ('9788535236996', 1), ('9788535236996', 2), 
 ('9788543024608', 1), ('9788543024608', 2), 
 ('9788580551723', 1), ('9788580551723', 2), 
 ('9788522112586', 1), ('9788522112586', 2), ('9788522112586', 3), 
 ('9788582602249', 1), ('9788582602249', 2), 
 ('9788535911664', 1), ('9788535911664', 2), 
 ('9788535911671', 1), ('9788535911671', 2), 
 ('9788501019141', 1);

-- usuarios
INSERT INTO usuario (id_usuario, tipo, nome, endereco, situacao, data_cadastro, data_cancelamento) VALUES
 (1, 'ALUNO', 'Ana Beatriz Souza', 'Rua Coronel Rangel, 120 - Centro, Sobral-CE', 'ATIVO', '2026-02-10 09:00:00', NULL),
 (2, 'ALUNO', 'Carlos Eduardo Lima', 'Av. Dom José, 450 - Junco, Sobral-CE', 'ATIVO', '2026-02-11 10:30:00', NULL),
 (3, 'ALUNO', 'Mariana Costa Pereira', 'Rua Anahid Andrade, 88 - Cohab II, Sobral-CE', 'ATIVO', '2026-02-12 14:00:00', NULL),
 (4, 'ALUNO', 'Pedro Henrique Alves', 'Rua Oriel Pontes, 301 - Dom Expedito, Sobral-CE', 'ATIVO', '2026-08-03 08:15:00', NULL),
 (5, 'ALUNO', 'Juliana Ferreira Dias', 'Rua Sen. Pompeu, 77 - Centro, Sobral-CE', 'CANCELADO', '2025-08-05 11:00:00', '2026-09-01 16:00:00'),
 (6, 'PROFESSOR', 'Roberto Nogueira', 'Rua Maestro José Gomes, 15 - Betânia, Sobral-CE', 'ATIVO', '2026-02-01 08:00:00', NULL),
 (7, 'PROFESSOR', 'Fernanda Moreira', 'Av. John Sanford, 900 - Pedrinhas, Sobral-CE', 'ATIVO', '2026-02-01 08:10:00', NULL),
 (8, 'PROFESSOR', 'Marcos Vinícius Silva', 'Rua Domingos Olímpio, 210 - Centro, Sobral-CE', 'ATIVO', '2026-02-02 09:00:00', NULL),
 (9, 'PROFESSOR', 'Letícia Barbosa', 'Rua Cel. Mont''Alverne, 55 - Centro, Sobral-CE', 'ATIVO', '2026-02-02 09:20:00', NULL),
 (10, 'FUNCIONARIO', 'José Raimundo Gomes', 'Rua Padre Ibiapina, 33 - Alto da Brasília, Sobral-CE','ATIVO', '2026-02-03 13:00:00', NULL),
 (11, 'FUNCIONARIO', 'Camila Rocha', 'Rua Visconde do Rio Branco, 64 - Centro, Sobral-CE','ATIVO', '2026-02-03 13:30:00', NULL);

-- subtipos
INSERT INTO aluno (id_usuario, matricula, cod_curso, data_ingresso, data_conclusao_prevista) VALUES
 (1, '2024001', 1, '2024-02-01', '2028-12-20'),
 (2, '2023015', 1, '2023-02-01', '2027-12-18'),
 (3, '2022107', 2, '2022-08-01', '2027-07-15'),
 (4, '2026033', 3, '2026-08-01', '2030-12-15'),
 (5, '2025044', 4, '2025-08-01', '2029-12-15');

INSERT INTO professor (id_usuario, mat_siape, cod_curso, regime_trabalho, data_contratacao) VALUES
 (6, '1234567', 1, '40h', '2015-03-10'),
 (7, '7654321', 1, 'DE', '2018-08-20'),
 (8, '2345678', 2, '20h', '2012-05-02'),
 (9, '3456789', 3, 'DE', '2020-01-15');

INSERT INTO funcionario (id_usuario, matricula) VALUES
 (10, 'F0001'), (11, 'F0002');

-- telefones
INSERT INTO telefone (id_usuario, numero) VALUES
 (1, '(88) 99911-0001'), (1, '(88) 3611-0001'),
 (2, '(88) 99911-0002'),
 (3, '(88) 99911-0003'), (3, '(85) 98811-0003'), (3, '(88) 3611-0003'),
 (4, '(88) 99911-0004'),
 (5, '(88) 99911-0005'),
 (6, '(88) 99922-0006'), (6, '(88) 3677-0006'),
 (7, '(88) 99922-0007'),
 (8, '(88) 99922-0008'),
 (9, '(88) 99922-0009'), (9, '(85) 98822-0009'),
 (10,'(88) 99933-0010'),
 (11,'(88) 99933-0011'), (11,'(88) 3611-0011');

-- emprestimos
INSERT INTO emprestimo (id_emprestimo, id_usuario, data_emprestimo) VALUES
 (1, 1, '2026-10-05'),
 (2, 2, '2026-11-02'),
 (3, 6, '2026-10-20'),
 (4, 10, '2026-10-01'),
 (5, 3, '2026-10-10'),
 (6, 8, '2026-09-15');

INSERT INTO item_emprestimo (id_emprestimo, isbn, num_exemplar, data_prevista_devolucao, data_devolucao, valor_multa) VALUES
 -- Empréstimo 1: usuário 1 (ALUNO, 15d, R$ 1,00/dia), data 2026-10-05 → prevista 2026-10-20
 (1, '9788543025001', 1, '2026-10-20', '2026-10-18',  0.00),  -- devolvido 2 dias antes
 (1, '9788543024974', 1, '2026-10-20', '2026-10-28',  8.00),  -- 8 dias × 1,00

 -- Empréstimo 2: usuário 2 (ALUNO, 15d), data 2026-11-02 → prevista 2026-11-17
 (2, '9788535236996', 1, '2026-11-17', NULL,          NULL),
 (2, '9788543025278', 1, '2026-11-17', NULL,          NULL),

 -- Empréstimo 3: usuário 6 (PROFESSOR, 30d, R$ 2,00/dia), data 2026-10-20 → prevista 2026-11-19
 (3, '9788535245356', 1, '2026-11-19', NULL,          NULL),
 (3, '9788522112586', 1, '2026-11-19', '2026-11-05',  0.00),  -- devolvido antes
 (3, '9788582602249', 1, '2026-11-19', NULL,          NULL),

 -- Empréstimo 4: usuário 10 (FUNCIONARIO, 21d, R$ 1,50/dia), data 2026-10-01 → prevista 2026-10-22
 (4, '9788535911664', 1, '2026-10-22', '2026-10-30', 12.00),  -- 8 dias × 1,50
 (4, '9788501019141', 1, '2026-10-22', NULL,          NULL),

 -- Empréstimo 5: usuário 3 (ALUNO, 15d), data 2026-10-10 → prevista 2026-10-25
 (5, '9788535911671', 1, '2026-10-25', NULL,          NULL),

 -- Empréstimo 6: usuário 8 (PROFESSOR, 30d, R$ 2,00/dia), data 2026-09-15 → prevista 2026-10-15
 (6, '9788580551723', 1, '2026-10-15', '2026-10-20', 10.00);  -- 5 dias × 2,00

-- reservas
INSERT INTO reserva (id_usuario, isbn, data_reserva) VALUES
 (3, '9788501019141', '2026-11-03 10:15:00'),
 (1, '9788501019141', '2026-11-04 14:30:00'),
 (7, '9788535245356', '2026-11-05 09:00:00'),
 (4, '9788535236996', '2026-11-06 16:45:00'),
 (11, '9788535911664', '2026-11-07 11:20:00'),
 (2, '9788543025001', '2026-11-08 08:50:00');