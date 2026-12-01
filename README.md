# Biblioteca Acadêmica - Equipe 556871


**Equipe 556871:**
* **Gustavo Paiva Aragão** - Matrícula: `556871` *(Líder)*
* **Vitória Emilly Santos Melo** - Matrícula: `557520`
* **Guilherme Agapito Lima** - Matrícula: `557609`

---

## 1. Documento Descritivo e Especificações Técnicas

### 1.1. Visão Geral da Arquitetura
O sistema foi desenvolvido sob uma arquitetura cliente-servidor em duas camadas bem definidas:
1. **Camada de Banco de Dados (SGBD Relacional):** Responsável pelo armazenamento persistente, integridade referencial, regras de negócio (via *Triggers* e *Check Constraints*), consultas consolidadas (via *Views*) e controle de acesso nativo por usuário (`GRANT` / `CREATE USER`).
2. **Camada de Aplicação (Desktop GUI):** Interface gráfica desenvolvida em Python que se conecta diretamente ao servidor MySQL utilizando as credenciais informadas na tela de login, adaptando os menus e operações permitidas conforme o perfil autenticado no banco.

### 1.2. Especificações do Ambiente de Desenvolvimento
* **Sistema Operacional Alvo:** Microsoft Windows 10 / 11 (64 bits).
* **Linguagem de Programação:** Python `3.15` (recomendado Python 3.10 ou superior).
* **Interpretador / Compilador:** CPython `3.15` (interpretador incluído na distribuição oficial do Python).

* **Ambiente de Desenvolvimento Integrado (IDE):** Visual Studio Code (VS Code) `1.95+` (com extensões oficiais *Python*, *Pylance* e *MySQL*).
* **Sistema Gerenciador de Banco de Dados (SGBD):** MySQL Server 8.0 (compatível com MySQL 5.7 ou superior).
* **Ferramenta de Modelagem:** MySQL Workbench `8.0` (utilizado para elaboração do Modelo Entidade-Relacionamento estendido `.mwb`). 

### 1.3. Bibliotecas e Dependências da Aplicação
* **`customtkinter` (`6.0.0`):** Biblioteca moderna baseada em `tkinter` para construção da interface gráfica (*widgets*, telas, tabelas e formulários).
* **`mysql-connector-python` (`26.10.0`):** Driver oficial para comunicação entre a aplicação Python e o servidor MySQL, com suporte a consultas parametrizadas e controle explícito de transações (`COMMIT` / `ROLLBACK`).
* **Módulos Nativos da Biblioteca Padrão Python:** `tkinter` (suporte a `ttk.Treeview` e caixas de diálogo), `datetime`, `decimal`, `re` e `unicodedata`.

### 1.4. Estrutura de Arquivos do Projeto
```text
TrabalhoBD-2026_2-Equipe556871/
├── executavel/
│   ├── Biblioteca_Equipe556871.exe
├── modelagem/
│   ├── modelagem_equipe556871.mwb 
│   ├── modelagem.pdf 
├── sql/
│   ├── criacao_equipe556871.sql
│   ├── povoamento_equipe556871.sql 
│   └── view_triggers_equipe556871.sql 
├── telas/
│   ├── login.py                   
│   ├── painel.py                  
│   ├── perfis.py                 
│   ├── crud.py                    
│   ├── entidades.py               
│   ├── usuarios.py                
│   └── widgets.py                  
├── main.py
├── config.py                          
├── db.py
├── util.py 
├── requirements.txt                      
└── README.md                          
```

---

## Parte 2: Manual de Utilização do Sistema

### 2.1. Instalação e Preparação do Banco de Dados
Antes de executar a aplicação pela primeira vez, é necessário preparar o banco de dados `equipe556871` em uma instância ativa do **MySQL Server**:

1. Abra o **MySQL Workbench** conectado com um usuário administrativo (`root`).
2. Execute os scripts SQL rigorosamente na seguinte ordem:
   * **Passo 1:** `criacao_equipe556871.sql` - Cria o schema `equipe556871` e todas as 16 tabelas com suas restrições de integridade.
   * **Passo 2:** `povoamento_equipe556871.sql` - Insere os tipos de usuário, cursos, categorias, subcategorias, editoras, autores, livros, exemplares, usuários, empréstimos e reservas de exemplo.
   * **Passo 3:** `view_triggers.sql` - Cria todas as *Views* de consulta, as *Triggers* de regras de negócio e os usuários iniciais do MySQL com suas respectivas permissões.


### 2.2. Execução da Aplicação

#### Opção A — Via Executável (Windows 10/11) — **Recomendada para usuários finais**
Não requer instalação do Python. Apenas dê um duplo clique no arquivo:
```
executavel/Biblioteca_Equipe556871.exe
```

#### Opção B — Via Código-Fonte (Python) — **Para desenvolvedores**
Se você **não tem o Python instalado**, siga estes passos:

1. **Instale o Python 3.10 ou superior:**
   - Baixe o instalador oficial em: https://www.python.org/downloads/windows/
   - **Importante:** Marque a opção **"Add Python to PATH"** durante a instalação.
   - Recomendado: Python 3.10+ (o sistema foi testado com Python 3.15).

2. **Verifique a instalação** abrindo um novo terminal (PowerShell ou Prompt de Comando):
   ```bash
   python --version
   pip --version
   ```

3. **Instale as dependências e execute:**
   ```bash
   pip install customtkinter mysql-connector-python
   
   python main.py
   ```

> **Nota:** Se o comando `python` não for reconhecido, tente `python3` ou reinicie o terminal após a instalação do Python.

### 2.3. Acesso ao Sistema (Tela de Login)
Na tela inicial, preencha os dados de autenticação diretamente no servidor MySQL:
* **Usuário:** Login cadastrado no MySQL (ver tabela de credenciais abaixo).
* **Senha:** Senha correspondente ao usuário.
* **Servidor / Porta:** Por padrão, `localhost` e `3306` (altere caso o MySQL esteja hospedado em outro endereço de rede).

#### Credenciais Pré-Cadastradas (após executar `view_triggers.sql`):

| Perfil de Acesso | Usuário (Login) | Senha Inicial | Descrição |
| :--- | :--- | :--- | :--- |
| **Administrador** | `Admin` | `Root` | Controle total sobre cadastros, regras, empréstimos e logins. |
| **Bibliotecário** | `bibliotecario` | `Bib@12345` | Consultas gerais e operação de empréstimos/devoluções. |
| **Leitor** | `2024001` *(ou outra matrícula)* | `Leitor@123` | Consulta ao acervo, histórico próprio e reservas online. |


---

### 2.4. Guia de Operações por Perfil

#### A. Perfil Administrador (`Admin`)
O Administrador possui acesso irrestrito a todas as funcionalidades do menu lateral:
1. **Consultas (Acervo, Empréstimos e Cadastros):** Permite pesquisar livros com filtros dinâmicos e visualizações agrupadas por *Categoria*, *Subcategoria*, *Editora*, *Ano* e *Autor*, além de acompanhar empréstimos em aberto, itens atrasados, usuários e reservas por livro.
2. **Operações:**
   * **Novo empréstimo:** Selecione um usuário ativo e adicione um ou mais exemplares disponíveis. O sistema calcula automaticamente a data prevista de devolução de acordo com o tipo do usuário (`15`, `21` ou `30` dias).
   * **Devolução:** Selecione um item em aberto e clique em **Devolver item selecionado**. Caso a devolução ocorra após a data prevista, o banco calcula e exibe imediatamente o valor da multa (`R$ 1,00`, `R$ 1,50` ou `R$ 2,00` por dia de atraso).
   * **Alterar empréstimo:** Permite ajustar a data prevista de devolução respeitando o prazo máximo permitido pelo perfil do usuário.
   * **Gerenciar reservas:** Permite registrar ou cancelar reservas de qualquer usuário ativo.
3. **Cadastros:**
   * **Usuários e logins:** Formulário unificado para cadastrar *Alunos*, *Professores* ou *Funcionários* com múltiplos telefones (separados por `;`). Ao inserir um usuário, o sistema cria automaticamente seu login no MySQL (usando a matrícula ou SIAPE como usuário) com as permissões restritas de leitor. Também permite cancelar/reativar cadastros e redefinir senhas.
   * **Demais Entidades:** Telas completas (Inserir, Alterar, Remover) para *Livros*, *Exemplares* (numeração sequencial automática), *Autores*, *Livro × Autor*, *Categorias*, *Subcategorias*, *Editoras*, *Cursos*, *Telefones*, *Tipos de usuário*, *Empréstimos* e *Reservas*.

#### B. Perfil Bibliotecário (`bibliotecario`)
Focado no atendimento de balcão da biblioteca:
1. **Consultas:** Acesso completo às pesquisas do acervo (disponibilidade de exemplares, filtros por categoria, autor, editora, ano), listagem de professores por curso, usuários cadastrados, reservas por livro e histórico de empréstimos/atrasos.
2. **Empréstimos:** Permissão para registrar **Novo empréstimo**, efetuar **Devolução** (com cálculo automático de multa) e **Alterar empréstimo** (prorrogação dentro do prazo limite). Não possui permissão para alterar cadastros estruturais (livros, usuários, autores).

#### C. Perfil Usuário / Leitor (Matrícula ou SIAPE)
Interface simplificada e isolada para consulta e autoatendimento:
1. **Consultas ao Acervo:** Pesquisa de livros por título, autor, editora, categoria, subcategoria ou ano, exibindo a quantidade total e disponível de exemplares em tempo real.
2. **Meus empréstimos:** Exibe exclusivamente os empréstimos vinculados ao usuário autenticado (filtrados via *View* `v_meus_emprestimos`), informando situação (`EM ABERTO`, `ATRASADO` ou `DEVOLVIDO`) e multa estimada/cobrada.
3. **Reservar livro:** Permite selecionar um livro do acervo para registrar uma reserva online e acompanhar suas reservas ativas.
4. **Meu cadastro:** Exibe os dados cadastrais do próprio usuário (`v_meu_cadastro`) e disponibiliza o botão **Solicitar cancelamento do cadastro** (bloqueado automaticamente caso o usuário possua livros pendentes de devolução).

---

### 2.5. Regras de Negócio Garantidas pelo Banco de Dados
Durante o uso do sistema, as seguintes validações são impostas diretamente pelas *Triggers* e *Constraints* do MySQL, exibindo mensagens explicativas na interface caso sejam violadas:
* **Bloqueio de aluno concluído:** Alunos com `data_conclusao_prevista` igual ou anterior à data atual têm o cadastro recusado.
* **Limite de empréstimos simultâneos:** Aluno (máx. 3 livros), Funcionário (máx. 4 livros) e Professor (máx. 5 livros).
* **Prazos e Multas:** Aluno (15 dias / R$ 1,00 por dia), Funcionário (21 dias / R$ 1,50 por dia) e Professor (30 dias / R$ 2,00 por dia).
* **Controle de Exemplares:** Um exemplar já emprestado não pode ser emprestado novamente até sua devolução; a quantidade de exemplares de cada livro é atualizada automaticamente a cada inserção ou remoção na tabela `exemplar`.
* **Autor Principal Único:** Cada livro pode ter apenas um autor marcado como principal.
* **Usuário Cancelado:** Usuários com situação `CANCELADO` ficam impedidos de realizar novos empréstimos ou reservas.