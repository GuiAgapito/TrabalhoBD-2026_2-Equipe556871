# Cadastro de usuários (aluno, professor e funcionário) e criação do login no MySQL
import re

import customtkinter as ctk

from config import DATABASE, SENHA_INICIAL
from db import ErroBD
from telas.widgets import ComboFK, Tabela, aviso, confirmar, erro, formatar, info
from util import parse_data

TIPOS = ["ALUNO", "PROFESSOR", "FUNCIONARIO"]
REGIMES = ["20h", "40h", "DE"]
LOGINS_RESERVADOS = {"admin", "bibliotecario", "root"}
VIEWS_LEITOR = (
    "v_livros", "v_livros_por_categoria", "v_livros_por_subcategoria",
    "v_livros_por_editora", "v_livros_por_ano", "v_livros_por_autor",
    "v_disponibilidade", "v_meu_cadastro", "v_meus_emprestimos", "v_minhas_reservas",
)

SQL_LISTA = (
    "SELECT id_usuario, tipo, nome, identificacao, cod_curso, curso, endereco, telefones, "
    "data_ingresso, data_conclusao_prevista, regime_trabalho, data_contratacao, "
    "situacao, data_cadastro, data_cancelamento FROM v_usuarios ORDER BY nome"
)
COLUNAS_TABELA = ["id_usuario", "tipo", "nome", "identificacao", "curso", "telefones", "situacao"]

# campos exibidos para cada tipo de usuário
CAMPOS_POR_TIPO = {
    "ALUNO": {"curso", "ingresso", "conclusao"},
    "PROFESSOR": {"curso", "regime", "contratacao"},
    "FUNCIONARIO": set(),
}


def _telefones(txt):
    # Separa os números por ';' ou ',' e remove duplicados
    vistos = []
    for t in re.split(r"[;,]", txt or ""):
        t = t.strip()
        if t and t not in vistos:
            vistos.append(t)
    return vistos


class UsuarioFrame(ctk.CTkFrame):
    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.atual = None            # registro (dict) selecionado na tabela
        self.registros = {}          # id_usuario -> registro completo da visão
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Usuários da biblioteca e logins de acesso",
                     font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))
        self.tabela = Tabela(self, altura=8)
        self.tabela.grid(row=1, column=0, sticky="nsew", padx=12)
        self.tabela.ao_selecionar(self._ao_selecionar)

        form = ctk.CTkFrame(self)
        form.grid(row=2, column=0, sticky="ew", padx=12, pady=8)
        self.cel = {}
        self.w = {}

        def campo(chave, rotulo, linha, coluna, widget, span=1):
            c = ctk.CTkFrame(form, fg_color="transparent")
            c.grid(row=linha, column=coluna, columnspan=span, padx=8, pady=3, sticky="ew")
            form.grid_columnconfigure(coluna, weight=1)
            rot = ctk.CTkLabel(c, text=rotulo)
            rot.pack(anchor="w")
            widget(c).pack(fill="x")
            self.cel[chave] = c
            return rot

        campo("tipo", "Tipo", 0, 0, self._mk_tipo)
        campo("nome", "Nome", 0, 1, lambda p: self._mk_entry(p, "nome"))
        self.rot_ident = campo("ident", "Matrícula", 0, 2, lambda p: self._mk_entry(p, "ident"))
        campo("endereco", "Endereço", 1, 0, lambda p: self._mk_entry(p, "endereco"), span=2)
        campo("curso", "Curso", 1, 2, lambda p: self._mk_curso(p))
        campo("ingresso", "Data de ingresso", 2, 0, lambda p: self._mk_entry(p, "ingresso", "AAAA-MM-DD"))
        campo("conclusao", "Conclusão prevista", 2, 1, lambda p: self._mk_entry(p, "conclusao", "AAAA-MM-DD"))
        campo("regime", "Regime de trabalho", 2, 2, self._mk_regime)
        campo("contratacao", "Data de contratação", 3, 0, lambda p: self._mk_entry(p, "contratacao", "AAAA-MM-DD"))
        campo("telefones", "Telefones (separe por ;)", 3, 1, lambda p: self._mk_entry(p, "telefones"), span=2)
        campo("senha", f"Senha do login (vazio = {SENHA_INICIAL})", 4, 0,
              lambda p: self._mk_entry(p, "senha", "", show="•"))
        self._ao_tipo("ALUNO")

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 6))

        def botao(texto, cmd, cor=None, larg=110):
            kw = {"fg_color": cor[0], "hover_color": cor[1]} if cor else {}
            ctk.CTkButton(barra, text=texto, width=larg, command=cmd, **kw).pack(side="left", padx=3, pady=2)

        vermelho, cinza = ("#c0392b", "#962d22"), ("gray50", "gray40")
        botao("Inserir", lambda: self._rodar(self.inserir))
        botao("Alterar", lambda: self._rodar(self.alterar))
        botao("Remover", lambda: self._rodar(self.remover), vermelho)
        botao("Cancelar cadastro", lambda: self._rodar(lambda: self.situacao("CANCELADO")), vermelho, 140)
        botao("Reativar cadastro", lambda: self._rodar(lambda: self.situacao("ATIVO")), cinza, 130)
        botao("Redefinir senha", lambda: self._rodar(self.redefinir_senha), cinza, 130)
        botao("Limpar", self.limpar, cinza, 80)
        ctk.CTkLabel(self, text="Tipo e matrícula/SIAPE não mudam na alteração. O login MySQL do usuário é a sua "
                                "matrícula/SIAPE.", text_color="gray45").grid(row=4, column=0, sticky="w", padx=14)

    def _mk_tipo(self, pai):
        w = ctk.CTkComboBox(pai, values=TIPOS, state="readonly", command=self._ao_tipo)
        w.set(TIPOS[0])
        self.w["tipo"] = w
        return w

    def _mk_regime(self, pai):
        w = ctk.CTkComboBox(pai, values=REGIMES, state="readonly")
        w.set(REGIMES[0])
        self.w["regime"] = w
        return w

    def _mk_curso(self, pai):
        w = ComboFK(pai, self.banco, "SELECT cod_curso, nome_curso FROM curso ORDER BY nome_curso")
        self.w["curso"] = w
        return w

    def _mk_entry(self, pai, chave, dica="", **kw):
        w = ctk.CTkEntry(pai, placeholder_text=dica, **kw)
        self.w[chave] = w
        return w

    def _ao_tipo(self, tipo):
        # Mostra só os campos que pertencem ao tipo escolhido
        visiveis = CAMPOS_POR_TIPO[tipo]
        for chave in ("curso", "ingresso", "conclusao", "regime", "contratacao"):
            if chave in visiveis:
                self.cel[chave].grid()
            else:
                self.cel[chave].grid_remove()
        self.rot_ident.configure(text="SIAPE" if tipo == "PROFESSOR" else "Matrícula")

    def _definir(self, chave, valor):
        w = self.w[chave]
        estado = w.cget("state") if isinstance(w, ctk.CTkEntry) else None
        if estado == "disabled":
            w.configure(state="normal")
        w.delete(0, "end")
        if valor not in (None, ""):
            w.insert(0, formatar(valor))
        if estado == "disabled":
            w.configure(state="disabled")

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        try:
            self.w["curso"].recarregar()
            cols, linhas = self.banco.consultar(SQL_LISTA)
        except ErroBD as e:
            erro(str(e))
            return
        self.registros = {l[0]: dict(zip(cols, l)) for l in linhas}
        idx = [cols.index(c) for c in COLUNAS_TABELA]
        self.tabela.carregar(COLUNAS_TABELA, [tuple(l[i] for i in idx) for l in linhas])
        self.atual = None

    def limpar(self):
        self.atual = None
        self.w["tipo"].configure(state="readonly")
        self.w["tipo"].set(TIPOS[0])
        self._ao_tipo(TIPOS[0])
        self.w["ident"].configure(state="normal")
        for chave in ("nome", "ident", "endereco", "ingresso", "conclusao", "contratacao", "telefones", "senha"):
            self._definir(chave, None)
        self.w["curso"].set("")
        self.w["regime"].set(REGIMES[0])
        self.tabela.tree.selection_remove(self.tabela.tree.selection())

    def _ao_selecionar(self):
        sel = self.tabela.selecionado()
        if not sel:
            return
        r = self.registros.get(sel["id_usuario"])
        if not r:
            return
        self.atual = r
        # Tipo e matrícula/SIAPE não mudam na edição
        self.w["tipo"].configure(state="normal")
        self.w["tipo"].set(r["tipo"])
        self.w["tipo"].configure(state="disabled")
        self._ao_tipo(r["tipo"])
        self._definir("nome", r["nome"])
        self.w["ident"].configure(state="normal")
        self._definir("ident", r["identificacao"])
        self.w["ident"].configure(state="disabled")
        self._definir("endereco", r["endereco"])
        self._definir("ingresso", r["data_ingresso"])
        self._definir("conclusao", r["data_conclusao_prevista"])
        self._definir("contratacao", r["data_contratacao"])
        self._definir("telefones", r["telefones"])
        self._definir("senha", None)
        if r["cod_curso"] is not None:
            self.w["curso"].definir((r["cod_curso"],))
        else:
            self.w["curso"].set("")
        self.w["regime"].set(r["regime_trabalho"] or REGIMES[0])

    def _rodar(self, fn):
        try:
            fn()
        except ValueError as e:
            aviso(str(e))
        except ErroBD as e:
            erro(str(e))

    def _texto(self, chave, rotulo):
        v = self.w[chave].get().strip()
        if not v:
            raise ValueError(f"Preencha o campo '{rotulo}'.")
        return v

    def _coletar(self, tipo):
        d = {"nome": self._texto("nome", "Nome"), "endereco": self._texto("endereco", "Endereço"),
             "telefones": _telefones(self.w["telefones"].get())}
        if tipo in ("ALUNO", "PROFESSOR"):
            curso = self.w["curso"].valor()
            if curso is None:
                raise ValueError("Escolha o curso.")
            d["curso"] = curso[0]
        if tipo == "ALUNO":
            d["ingresso"] = parse_data(self._texto("ingresso", "Data de ingresso"))
            d["conclusao"] = parse_data(self._texto("conclusao", "Conclusão prevista"))
        elif tipo == "PROFESSOR":
            d["regime"] = self.w["regime"].get()
            d["contratacao"] = parse_data(self._texto("contratacao", "Data de contratação"))
        return d

    def _validar_login(self, login):
        if not login or not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", login):
            raise ValueError("Matrícula/SIAPE inválida para login MySQL (use apenas letras, números, '_', '.' ou '-').")
        if login.lower() in LOGINS_RESERVADOS or login.lower().startswith("mysql."):
            raise ValueError("Esta matrícula/SIAPE coincide com um login reservado do sistema.")

    def _criar_login_mysql(self, login, senha):
        self._validar_login(login)
        if not senha or len(senha) < 4:
            raise ValueError("A senha deve ter pelo menos 4 caracteres.")
        self.banco.executar(f"DROP USER IF EXISTS '{login}'@'%'")
        self.banco.executar(f"CREATE USER '{login}'@'%' IDENTIFIED BY %s", (senha,))
        for view in VIEWS_LEITOR:
            self.banco.executar(f"GRANT SELECT ON {DATABASE}.{view} TO '{login}'@'%'")
        self.banco.executar(f"GRANT INSERT ON {DATABASE}.reserva TO '{login}'@'%'")
        self.banco.executar(f"GRANT SELECT (id_usuario, situacao), UPDATE (situacao) ON {DATABASE}.usuario TO '{login}'@'%'")

    def _remover_login_mysql(self, login):
        if login and re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", login):
            if login.lower() not in LOGINS_RESERVADOS and not login.lower().startswith("mysql."):
                self.banco.executar(f"DROP USER IF EXISTS '{login}'@'%'")

    def inserir(self):
        if self.atual:
            raise ValueError("Há um usuário selecionado: clique em 'Limpar' antes de inserir um novo.")
        tipo = self.w["tipo"].get()
        ident = self._texto("ident", "SIAPE" if tipo == "PROFESSOR" else "Matrícula")
        self._validar_login(ident)
        d = self._coletar(tipo)
        senha = self.w["senha"].get() or SENHA_INICIAL
        if len(senha) < 4:
            raise ValueError("A senha deve ter pelo menos 4 caracteres.")
        # Grava usuário, subtipo e telefones juntos; se uma trigger barrar, desfaz tudo
        with self.banco.transacao() as cur:
            cur.execute("INSERT INTO usuario (tipo, nome, endereco) VALUES (%s, %s, %s)",
                        (tipo, d["nome"], d["endereco"]))
            uid = cur.lastrowid
            if tipo == "ALUNO":
                cur.execute("INSERT INTO aluno (id_usuario, matricula, cod_curso, data_ingresso, "
                            "data_conclusao_prevista) VALUES (%s, %s, %s, %s, %s)",
                            (uid, ident, d["curso"], d["ingresso"], d["conclusao"]))
            elif tipo == "PROFESSOR":
                cur.execute("INSERT INTO professor (id_usuario, mat_siape, cod_curso, regime_trabalho, "
                            "data_contratacao) VALUES (%s, %s, %s, %s, %s)",
                            (uid, ident, d["curso"], d["regime"], d["contratacao"]))
            else:
                cur.execute("INSERT INTO funcionario (id_usuario, matricula) VALUES (%s, %s)", (uid, ident))
            for tel in d["telefones"]:
                cur.execute("INSERT INTO telefone (id_usuario, numero) VALUES (%s, %s)", (uid, tel))
        # Cria o login fora da transação
        try:
            self._criar_login_mysql(ident, senha)
        except ErroBD as e:
            aviso(f"Usuário cadastrado, mas o login de acesso não foi criado:\n{e}\n"
                  "Use 'Redefinir senha' para tentar novamente.")
        else:
            info(f"Usuário cadastrado.\nLogin: {ident}\nSenha: {senha}")
        self.carregar()
        self.limpar()

    def alterar(self):
        if not self.atual:
            raise ValueError("Selecione um usuário na tabela para alterar.")
        r = self.atual
        d = self._coletar(r["tipo"])
        uid = r["id_usuario"]
        with self.banco.transacao() as cur:
            cur.execute("UPDATE usuario SET nome = %s, endereco = %s WHERE id_usuario = %s",
                        (d["nome"], d["endereco"], uid))
            if r["tipo"] == "ALUNO":
                cur.execute("UPDATE aluno SET cod_curso = %s, data_ingresso = %s, data_conclusao_prevista = %s "
                            "WHERE id_usuario = %s", (d["curso"], d["ingresso"], d["conclusao"], uid))
            elif r["tipo"] == "PROFESSOR":
                cur.execute("UPDATE professor SET cod_curso = %s, regime_trabalho = %s, data_contratacao = %s "
                            "WHERE id_usuario = %s", (d["curso"], d["regime"], d["contratacao"], uid))
            cur.execute("DELETE FROM telefone WHERE id_usuario = %s", (uid,))
            for tel in d["telefones"]:
                cur.execute("INSERT INTO telefone (id_usuario, numero) VALUES (%s, %s)", (uid, tel))
        info("Usuário alterado com sucesso.")
        self.carregar()
        self.limpar()

    def remover(self):
        if not self.atual:
            raise ValueError("Selecione um usuário na tabela para remover.")
        if not confirmar("Remover o usuário (e o login de acesso dele)?\n"
                         "Usuários com histórico de empréstimos não podem ser removidos: use 'Cancelar cadastro'."):
            return
        ident = self.atual["identificacao"]
        self.banco.executar("DELETE FROM usuario WHERE id_usuario = %s", (self.atual["id_usuario"],))
        self._remover_login_mysql(ident)
        info("Usuário removido.")
        self.carregar()
        self.limpar()

    def situacao(self, nova):
        if not self.atual:
            raise ValueError("Selecione um usuário na tabela.")
        self.banco.executar("UPDATE usuario SET situacao = %s WHERE id_usuario = %s",
                            (nova, self.atual["id_usuario"]))
        info("Cadastro cancelado." if nova == "CANCELADO" else "Cadastro reativado.")
        self.carregar()
        self.limpar()

    def redefinir_senha(self):
        if not self.atual:
            raise ValueError("Selecione um usuário na tabela.")
        senha = self.w["senha"].get() or SENHA_INICIAL
        self._criar_login_mysql(self.atual["identificacao"], senha)
        info(f"Login '{self.atual['identificacao']}' (re)criado.\nSenha: {senha}")
        self._definir("senha", None)
