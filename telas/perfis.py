# Monta o painel e as telas de cada perfil (admin, bibliotecário e leitor)
import unicodedata
from datetime import date, timedelta

import customtkinter as ctk

from db import ErroBD
from telas.crud import CrudFrame
from telas.entidades import ENTIDADES
from telas.painel import Painel
from telas.usuarios import UsuarioFrame
from telas.widgets import ComboFK, Tabela, aviso, confirmar, erro, formatar, info, rotulo_coluna
from util import moeda, parse_data

TODOS = "(todos)"

SQL_NAO_EMPRESTADO = (
    "NOT EXISTS (SELECT 1 FROM item_emprestimo i WHERE i.isbn = x.isbn "
    "AND i.num_exemplar = x.num_exemplar AND i.data_devolucao IS NULL)"
)

# Consultas baseadas nas views do banco
SQL_ACERVO = (
    "SELECT v.isbn, v.titulo, v.ano_lancamento, v.editora, v.categoria, v.subcategoria, "
    "v.autores, d.qtd_exemplares, d.emprestados, d.disponiveis "
    "FROM v_livros v JOIN v_disponibilidade d ON d.isbn = v.isbn ORDER BY v.titulo"
)

SQL_POR_CATEGORIA = (
    "SELECT categoria, subcategoria, isbn, titulo, ano_lancamento, editora, qtd_exemplares "
    "FROM v_livros_por_categoria ORDER BY categoria, subcategoria, titulo"
)
SQL_POR_SUBCATEGORIA = (
    "SELECT categoria, subcategoria, isbn, titulo, ano_lancamento, editora, qtd_exemplares "
    "FROM v_livros_por_subcategoria ORDER BY subcategoria, categoria, titulo"
)
SQL_POR_EDITORA = (
    "SELECT editora, isbn, titulo, ano_lancamento, categoria, subcategoria, qtd_exemplares "
    "FROM v_livros_por_editora ORDER BY editora, titulo"
)
SQL_POR_ANO = (
    "SELECT ano_lancamento, isbn, titulo, editora, categoria, subcategoria, qtd_exemplares "
    "FROM v_livros_por_ano ORDER BY ano_lancamento, titulo"
)
SQL_POR_AUTOR = (
    "SELECT autor, nacionalidade, isbn, titulo, ano_lancamento, editora, autor_principal "
    "FROM v_livros_por_autor ORDER BY autor, titulo"
)
SQL_PROFESSORES = (
    "SELECT nome_curso, professor, mat_siape, regime_trabalho, data_contratacao "
    "FROM v_professores_curso ORDER BY nome_curso, professor"
)
SQL_USUARIOS_CONSULTA = (
    "SELECT id_usuario, tipo, nome, identificacao, curso, telefones, endereco, situacao, "
    "data_cadastro, data_cancelamento FROM v_usuarios ORDER BY tipo, nome"
)
SQL_RESERVAS_POR_LIVRO = (
    "SELECT titulo, isbn, usuario, tipo, data_reserva "
    "FROM v_reservas_livro ORDER BY titulo, data_reserva"
)

SQL_HISTORICO = (
    "SELECT id_emprestimo, usuario AS nome, tipo, titulo, isbn, num_exemplar, data_emprestimo, "
    "data_prevista_devolucao, data_devolucao, valor_multa, situacao, multa_estimada "
    "FROM v_emprestimos ORDER BY data_emprestimo DESC, id_emprestimo DESC"
)

SQL_ABERTOS = (
    "SELECT id_emprestimo, usuario AS nome, titulo, isbn, num_exemplar, data_emprestimo, "
    "data_prevista_devolucao, situacao, "
    "GREATEST(DATEDIFF(CURDATE(), data_prevista_devolucao), 0) AS dias_atraso, multa_estimada "
    "FROM v_emprestimos WHERE situacao <> 'DEVOLVIDO' "
)

SQL_EM_ABERTO = SQL_ABERTOS + "ORDER BY data_prevista_devolucao"
SQL_ATRASADOS = SQL_ABERTOS + "AND situacao = 'ATRASADO' ORDER BY data_prevista_devolucao"

SQL_MEUS_EMPRESTIMOS = (
    "SELECT id_emprestimo, titulo, isbn, num_exemplar, data_emprestimo, data_prevista_devolucao, "
    "data_devolucao, valor_multa, situacao, multa_estimada FROM v_meus_emprestimos"
)
SQL_MINHAS_RESERVAS = "SELECT isbn, titulo, data_reserva FROM v_minhas_reservas"

SQL_USUARIOS_ATIVOS = (
    "SELECT id_usuario, CONCAT(nome, ' (', tipo, ')') FROM usuario WHERE situacao = 'ATIVO' ORDER BY nome"
)
SQL_LIVROS_VIEW = "SELECT isbn, titulo FROM v_livros ORDER BY titulo"

SQL_EXEMPLARES_LIVRES = (
    "SELECT x.isbn, x.num_exemplar, CONCAT(l.titulo, ' (ex. ', x.num_exemplar, ')') "
    "FROM exemplar x JOIN livro l ON l.isbn = x.isbn "
    f"WHERE {SQL_NAO_EMPRESTADO} ORDER BY l.titulo, x.num_exemplar"
)

SQL_RESERVAS = (
    "SELECT id_usuario, usuario AS nome, tipo, titulo, isbn, data_reserva "
    "FROM v_reservas_livro ORDER BY data_reserva DESC"
)


def _seguro(fn):
    # Executa a ação e mostra aviso ou erro na tela se falhar
    try:
        fn()
    except ValueError as e:
        aviso(str(e))
    except ErroBD as e:
        erro(str(e))


def _sem_acento(txt):
    return unicodedata.normalize("NFD", txt).encode("ascii", "ignore").decode().lower()


class ConsultaFrame(ctk.CTkFrame):
    # Tela de consulta somente leitura; aceita agrupamento e filtros por texto ou lista

    def __init__(self, master, banco, titulo, sql, agrupar=(), filtros=(), busca=True):
        super().__init__(master, fg_color="transparent")
        self.banco, self.sql, self.busca = banco, sql, busca
        self.agrupar = tuple(agrupar)
        self.filtros = [{"rotulo": r, "colunas": (c,) if isinstance(c, str) else tuple(c), "tipo": t}
                        for r, c, t in filtros]
        self.cols, self.linhas = [], []
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text=titulo, font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        if self.filtros:
            caixa = ctk.CTkFrame(self, fg_color="transparent")
            caixa.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 4))
            for i, f in enumerate(self.filtros):
                cel = ctk.CTkFrame(caixa, fg_color="transparent")
                cel.grid(row=i // 4, column=i % 4, padx=(0, 10), pady=2, sticky="w")
                ctk.CTkLabel(cel, text=f["rotulo"], text_color="gray40").pack(anchor="w")
                if f["tipo"] == "texto":
                    w = ctk.CTkEntry(cel, width=180)
                    w.bind("<KeyRelease>", lambda e: self.filtrar())
                else:
                    w = ctk.CTkComboBox(cel, width=180, values=[TODOS], state="readonly",
                                        command=lambda v: self.filtrar())
                    w.set(TODOS)
                w.pack()
                f["widget"] = w

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))
        self.filtro = ctk.CTkEntry(barra, width=300, placeholder_text="Filtrar por qualquer campo")
        if busca:
            self.filtro.pack(side="left")
            self.filtro.bind("<KeyRelease>", lambda e: self.filtrar())
        ctk.CTkButton(barra, text="Atualizar", width=100, command=self.carregar).pack(side="left", padx=8)
        ctk.CTkButton(barra, text="Limpar filtros", width=110, fg_color="gray50", hover_color="gray40",
                      command=self.limpar_filtros).pack(side="left")
        self.contagem = ctk.CTkLabel(barra, text="", text_color="gray45")
        self.contagem.pack(side="right")

        self.tabela = Tabela(self, altura=14)
        self.tabela.grid(row=3, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        try:
            self.cols, self.linhas = self.banco.consultar(self.sql)
        except ErroBD as e:
            erro(str(e))
            return
        for f in self.filtros:
            f["idx"] = [self.cols.index(c) for c in f["colunas"]]
        self.filtrar()

    def limpar_filtros(self):
        self.filtro.delete(0, "end")
        for f in self.filtros:
            if f["tipo"] == "texto":
                f["widget"].delete(0, "end")
            else:
                f["widget"].set(TODOS)
        self.filtrar()

    def _passa(self, linha, ignorar=None):
        # Verifica se a linha passa na busca geral e nos filtros 
        termo = self.filtro.get().strip().lower() if self.busca else ""
        if termo and termo not in " ".join(formatar(v) for v in linha).lower():
            return False
        for k, f in enumerate(self.filtros):
            if k == ignorar:
                continue
            sel = f["widget"].get().strip()
            if not sel or sel == TODOS:
                continue
            if f["tipo"] == "texto":
                if not any(sel.lower() in formatar(linha[i]).lower() for i in f["idx"]):
                    return False
            elif formatar(linha[f["idx"][0]]) != sel:
                return False
        return True

    def _atualizar_opcoes(self):
        # Atualiza as opções dos combos considerando os outros filtros já marcados
        for k, f in enumerate(self.filtros):
            if f["tipo"] != "lista":
                continue
            i = f["idx"][0]
            vals = {formatar(l[i]) for l in self.linhas if l[i] is not None and self._passa(l, k)}
            vals = sorted(vals, key=_sem_acento)
            atual = f["widget"].get()
            f["widget"].configure(values=[TODOS] + vals)
            if atual not in vals:
                f["widget"].set(TODOS)

    def filtrar(self):
        if not self.cols:          # nada carregado ainda (ou falha na consulta)
            return
        self._atualizar_opcoes()
        linhas = [l for l in self.linhas if self._passa(l)]
        if self.agrupar:
            idx_g = [self.cols.index(c) for c in self.agrupar]
            idx_v = [i for i, c in enumerate(self.cols) if c not in self.agrupar]
            grupos = {}
            for l in linhas:
                chave = " › ".join(formatar(l[i]) for i in idx_g)
                grupos.setdefault(chave, []).append(tuple(l[i] for i in idx_v))
            self.tabela.carregar_agrupado([self.cols[i] for i in idx_v], list(grupos.items()))
        else:
            self.tabela.carregar(self.cols, linhas)
        self.contagem.configure(text=f"{len(linhas)} registro(s)")


class EmprestimoFrame(ctk.CTkFrame):
    # Tela para registrar empréstimo

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.itens = []
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Registrar empréstimo", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        form.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(form, text="Usuário").grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
        ctk.CTkLabel(form, text="Exemplar disponível").grid(row=0, column=1, sticky="w", padx=10, pady=(8, 0))
        self.usuario = ComboFK(form, banco, SQL_USUARIOS_ATIVOS)
        self.usuario.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.exemplar = ComboFK(form, banco, SQL_EXEMPLARES_LIVRES)
        self.exemplar.grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 10))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=2, column=0, sticky="ew", padx=12)
        ctk.CTkButton(barra, text="Adicionar exemplar", width=150,
                      command=lambda: _seguro(self.adicionar)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Remover da lista", width=130, fg_color="gray50", hover_color="gray40",
                      command=self.remover).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Registrar empréstimo", width=160,
                      command=lambda: _seguro(self.registrar)).pack(side="right", padx=4)

        self.tabela = Tabela(self, altura=10)
        self.tabela.grid(row=3, column=0, sticky="nsew", padx=12, pady=8)
        self._mostrar()

    def ao_exibir(self):
        self.usuario.recarregar()
        self.exemplar.recarregar()

    def _mostrar(self):
        self.tabela.carregar(["isbn", "num_exemplar", "titulo"], self.itens)

    def adicionar(self):
        chave = self.exemplar.valor()
        if chave is None:
            raise ValueError("Escolha um exemplar.")
        if any(i[0] == chave[0] and i[1] == chave[1] for i in self.itens):
            raise ValueError("Este exemplar já está na lista.")
        rotulo = self.exemplar.get().split(" - ", 1)[-1]
        self.itens.append((chave[0], chave[1], rotulo))
        self._mostrar()

    def remover(self):
        sel = self.tabela.selecionado()
        if not sel:
            aviso("Selecione um item da lista para remover.")
            return
        self.itens = [i for i in self.itens
                      if not (i[0] == sel["isbn"] and i[1] == sel["num_exemplar"])]
        self._mostrar()

    def registrar(self):
        chave = self.usuario.valor()
        if chave is None:
            raise ValueError("Escolha o usuário.")
        if not self.itens:
            raise ValueError("Adicione ao menos um exemplar.")
        id_usuario = chave[0]
        # Busca o prazo do tipo de usuário para calcular a data prevista de devolução
        _, linhas = self.banco.consultar(
            "SELECT t.prazo_dias FROM usuario u JOIN tipo_usuario t ON t.tipo = u.tipo "
            "WHERE u.id_usuario = %s", (id_usuario,))
        if not linhas:
            raise ValueError("Não foi possível determinar o prazo de devolução deste usuário.")
        prevista = date.today() + timedelta(days=int(linhas[0][0]))
        with self.banco.transacao() as cur:
            cur.execute("INSERT INTO emprestimo (id_usuario, data_emprestimo) VALUES (%s, CURDATE())",
                        (id_usuario,))
            id_emprestimo = cur.lastrowid
            for isbn, num, _ in self.itens:
                cur.execute(
                    "INSERT INTO item_emprestimo (id_emprestimo, isbn, num_exemplar, data_prevista_devolucao) "
                    "VALUES (%s, %s, %s, %s)", (id_emprestimo, isbn, num, prevista))
        info(f"Empréstimo nº {id_emprestimo} registrado.\nDevolução prevista para {prevista.strftime('%d/%m/%Y')}.")
        self.itens = []
        self._mostrar()
        self.usuario.recarregar()
        self.exemplar.recarregar()


class DevolucaoFrame(ctk.CTkFrame):
    # Tela para registrar devolução de itens em aberto

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Registrar devolução", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 6))
        ctk.CTkButton(barra, text="Devolver item selecionado", width=190,
                      command=lambda: _seguro(self.devolver)).pack(side="left")
        ctk.CTkButton(barra, text="Atualizar", width=100, fg_color="gray50", hover_color="gray40",
                      command=self.carregar).pack(side="left", padx=8)
        ctk.CTkLabel(barra, text="A multa, se houver, é calculada automaticamente.",
                     text_color="gray45").pack(side="right")

        self.tabela = Tabela(self, altura=14)
        self.tabela.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        try:
            cols, linhas = self.banco.consultar(SQL_EM_ABERTO)
            self.tabela.carregar(cols, linhas)
        except ErroBD as e:
            erro(str(e))

    def devolver(self):
        sel = self.tabela.selecionado()
        if not sel:
            raise ValueError("Selecione na tabela o item a ser devolvido.")
        if not confirmar(f"Registrar a devolução de '{sel['titulo']}' (ex. {sel['num_exemplar']})?"):
            return
        chave = (sel["id_emprestimo"], sel["isbn"], sel["num_exemplar"])
        self.banco.executar(
            "UPDATE item_emprestimo SET data_devolucao = CURDATE() "
            "WHERE id_emprestimo = %s AND isbn = %s AND num_exemplar = %s", chave)
        # Lê a multa calculada pela trigger após registrar a devolução
        linhas = self.banco.consultar_dicts(
            "SELECT valor_multa FROM item_emprestimo "
            "WHERE id_emprestimo = %s AND isbn = %s AND num_exemplar = %s", chave)
        multa = linhas[0]["valor_multa"] if linhas else None
        if multa is not None and float(multa) > 0:
            info(f"Devolução registrada fora do prazo.\nMulta por atraso: {moeda(multa)}.")
        else:
            info("Devolução registrada dentro do prazo (sem multa).")
        self.carregar()


class AlterarEmprestimoFrame(ctk.CTkFrame):
    # Tela para alterar a data prevista de devolução de itens em aberto

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Alterar empréstimo (data prevista de devolução)",
                     font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 6))
        ctk.CTkLabel(barra, text="Nova data prevista:").pack(side="left")
        self.nova = ctk.CTkEntry(barra, width=150, placeholder_text="AAAA-MM-DD")
        self.nova.pack(side="left", padx=6)
        ctk.CTkButton(barra, text="Alterar item selecionado", width=190,
                      command=lambda: _seguro(self.alterar)).pack(side="left", padx=6)
        ctk.CTkButton(barra, text="Atualizar", width=100, fg_color="gray50", hover_color="gray40",
                      command=self.carregar).pack(side="left")
        ctk.CTkLabel(barra, text="A data deve respeitar o prazo máximo do tipo de usuário.",
                     text_color="gray45").pack(side="right")

        self.tabela = Tabela(self, altura=14)
        self.tabela.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.tabela.ao_selecionar(self._ao_selecionar)

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        try:
            cols, linhas = self.banco.consultar(SQL_EM_ABERTO)
            self.tabela.carregar(cols, linhas)
        except ErroBD as e:
            erro(str(e))

    def _ao_selecionar(self):
        sel = self.tabela.selecionado()
        if sel:
            self.nova.delete(0, "end")
            self.nova.insert(0, formatar(sel["data_prevista_devolucao"]))

    def alterar(self):
        sel = self.tabela.selecionado()
        if not sel:
            raise ValueError("Selecione na tabela o item a ser alterado.")
        nova = parse_data(self.nova.get())
        self.banco.executar(
            "UPDATE item_emprestimo SET data_prevista_devolucao = %s "
            "WHERE id_emprestimo = %s AND isbn = %s AND num_exemplar = %s",
            (nova, sel["id_emprestimo"], sel["isbn"], sel["num_exemplar"]))
        info(f"Data prevista alterada para {nova.strftime('%d/%m/%Y')}.")
        self.carregar()


class ReservaFrame(ctk.CTkFrame):
    # Tela de reservas do admin

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Reservas de livros", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        form.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkLabel(form, text="Usuário").grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
        ctk.CTkLabel(form, text="Livro").grid(row=0, column=1, sticky="w", padx=10, pady=(8, 0))
        self.usuario = ComboFK(form, banco, SQL_USUARIOS_ATIVOS)
        self.usuario.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.livro = ComboFK(form, banco, SQL_LIVROS_VIEW)
        self.livro.grid(row=1, column=1, sticky="ew", padx=10, pady=(0, 10))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=2, column=0, sticky="ew", padx=12)
        ctk.CTkButton(barra, text="Reservar", width=110,
                      command=lambda: _seguro(self.reservar)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Cancelar reserva", width=140, fg_color="#c0392b",
                      hover_color="#962d22",
                      command=lambda: _seguro(self.cancelar)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Atualizar", width=100, fg_color="gray50", hover_color="gray40",
                      command=self.carregar).pack(side="left", padx=4)

        self.tabela = Tabela(self, altura=10)
        self.tabela.grid(row=3, column=0, sticky="nsew", padx=12, pady=8)

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        self.usuario.recarregar()
        self.livro.recarregar()
        try:
            cols, linhas = self.banco.consultar(SQL_RESERVAS)
            self.tabela.carregar(cols, linhas)
        except ErroBD as e:
            erro(str(e))

    def reservar(self):
        u, l = self.usuario.valor(), self.livro.valor()
        if u is None or l is None:
            raise ValueError("Escolha o usuário e o livro.")
        self.banco.executar(
            "INSERT INTO reserva (id_usuario, isbn, data_reserva) VALUES (%s, %s, NOW())", (u[0], l[0]))
        info("Reserva registrada com sucesso.")
        self.carregar()

    def cancelar(self):
        sel = self.tabela.selecionado()
        if not sel:
            raise ValueError("Selecione uma reserva na tabela.")
        if not confirmar("Deseja realmente cancelar a reserva selecionada?"):
            return
        self.banco.executar(
            "DELETE FROM reserva WHERE id_usuario = %s AND isbn = %s AND data_reserva = %s",
            (sel["id_usuario"], sel["isbn"], sel["data_reserva"]))
        info("Reserva cancelada.")
        self.carregar()


class ReservaLeitorFrame(ctk.CTkFrame):
    # Tela de reservas do usuário logado

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text="Reservar livro e minhas reservas", font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        form.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(form, text="Livro").grid(row=0, column=0, sticky="w", padx=10, pady=(8, 0))
        self.livro = ComboFK(form, banco, SQL_LIVROS_VIEW)
        self.livro.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=2, column=0, sticky="ew", padx=12)
        ctk.CTkButton(barra, text="Reservar", width=110,
                      command=lambda: _seguro(self.reservar)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Atualizar", width=100, fg_color="gray50", hover_color="gray40",
                      command=self.carregar).pack(side="left", padx=4)

        self.tabela = Tabela(self, altura=10)
        self.tabela.grid(row=3, column=0, sticky="nsew", padx=12, pady=8)

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        self.livro.recarregar()
        try:
            cols, linhas = self.banco.consultar(SQL_MINHAS_RESERVAS)
            self.tabela.carregar(cols, linhas)
        except ErroBD as e:
            erro(str(e))

    def reservar(self):
        l = self.livro.valor()
        if l is None:
            raise ValueError("Escolha o livro.")
        id_usuario = self.banco.cadastro["id_usuario"]
        self.banco.executar(
            "INSERT INTO reserva (id_usuario, isbn, data_reserva) VALUES (%s, %s, NOW())",
            (id_usuario, l[0]),
        )
        info("Reserva registrada com sucesso.")
        self.carregar()


class MeuCadastroFrame(ctk.CTkFrame):
    # Tela onde o usuário vê seus dados e pode cancelar o próprio cadastro

    def __init__(self, master, banco):
        super().__init__(master, fg_color="transparent")
        self.banco = banco
        ctk.CTkLabel(self, text="Meu cadastro", font=("Segoe UI", 18, "bold")).pack(
            anchor="w", padx=12, pady=(10, 4))
        self.caixa = ctk.CTkFrame(self)
        self.caixa.pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(self, text="Solicitar cancelamento do cadastro", fg_color="#c0392b",
                      hover_color="#962d22", width=260,
                      command=lambda: _seguro(self.cancelar)).pack(anchor="w", padx=12, pady=6)
        ctk.CTkLabel(self, text="Com o cadastro cancelado não é possível fazer reservas nem empréstimos.",
                     text_color="gray45").pack(anchor="w", padx=12)

    def ao_exibir(self):
        for w in self.caixa.winfo_children():
            w.destroy()
        try:
            cols, linhas = self.banco.consultar("SELECT * FROM v_meu_cadastro")
        except ErroBD as e:
            erro(str(e))
            return
        if not linhas:
            return
        for i, (c, v) in enumerate(zip(cols, linhas[0])):
            if c == "cod_curso":
                continue
            ctk.CTkLabel(self.caixa, text=rotulo_coluna(c) + ":", font=("Segoe UI", 12, "bold")).grid(
                row=i, column=0, sticky="e", padx=(12, 6), pady=2)
            ctk.CTkLabel(self.caixa, text=formatar(v) or "—").grid(row=i, column=1, sticky="w", padx=6, pady=2)

    def cancelar(self):
        if not confirmar("Deseja realmente solicitar o cancelamento do seu cadastro?"):
            return
        id_usuario = self.banco.cadastro["id_usuario"]
        self.banco.executar("UPDATE usuario SET situacao = 'CANCELADO' WHERE id_usuario = %s", (id_usuario,))
        info("Cadastro cancelado.")
        self.ao_exibir()


def _consulta(banco, titulo, sql, **kw):
    return lambda m: ConsultaFrame(m, banco, titulo, sql, **kw)


def _crud(banco, nome):
    return lambda m: CrudFrame(m, banco, ENTIDADES[nome])


# Blocos de menu reutilizados entre os perfis
def _consultas_acervo(banco):
    return [
        ("Pesquisar livros", _consulta(
            banco, "Pesquisar livros e disponibilidade de exemplares", SQL_ACERVO,
            filtros=[("Título", "titulo", "texto"), ("Autor", "autores", "texto"),
                     ("Editora", "editora", "lista"), ("Categoria", "categoria", "lista"),
                     ("Subcategoria", "subcategoria", "lista"), ("Ano de publicação", "ano_lancamento", "lista")])),
        ("Por categoria", _consulta(
            banco, "Livros por categoria (ordem alfabética)", SQL_POR_CATEGORIA, agrupar=("categoria",),
            filtros=[("Categoria", "categoria", "lista"), ("Subcategoria", "subcategoria", "lista"),
                     ("Editora", "editora", "lista")])),
        ("Por subcategoria", _consulta(
            banco, "Livros por subcategoria (ordem alfabética)", SQL_POR_SUBCATEGORIA,
            agrupar=("categoria", "subcategoria"),
            filtros=[("Categoria", "categoria", "lista"), ("Subcategoria", "subcategoria", "lista")])),
        ("Por editora", _consulta(
            banco, "Livros por editora (ordem alfabética)", SQL_POR_EDITORA, agrupar=("editora",),
            filtros=[("Editora", "editora", "lista")])),
        ("Por ano", _consulta(
            banco, "Livros por ano de publicação", SQL_POR_ANO, agrupar=("ano_lancamento",),
            filtros=[("Ano", "ano_lancamento", "lista")])),
        ("Por autor", _consulta(
            banco, "Livros por autor (ordem alfabética)", SQL_POR_AUTOR, agrupar=("autor", "nacionalidade"),
            filtros=[("Autor", "autor", "lista")])),
    ]


def _consultas_emprestimos(banco):
    return [
        ("Empréstimos", _consulta(
            banco, "Histórico de empréstimos", SQL_HISTORICO,
            filtros=[("Usuário", "nome", "texto"), ("Tipo", "tipo", "lista"), ("Situação", "situacao", "lista")])),
        ("Em aberto", _consulta(banco, "Empréstimos em aberto", SQL_EM_ABERTO)),
        ("Atrasados", _consulta(banco, "Itens em atraso", SQL_ATRASADOS)),
    ]


def _consultas_cadastros(banco):
    return [
        ("Consultar usuários", _consulta(
            banco, "Usuários cadastrados", SQL_USUARIOS_CONSULTA, agrupar=("tipo",),
            filtros=[("Nome", "nome", "texto"), ("Curso", "curso", "lista"), ("Situação", "situacao", "lista")])),
        ("Professores por curso", _consulta(
            banco, "Professores por curso (ordem alfabética)", SQL_PROFESSORES, agrupar=("nome_curso",),
            filtros=[("Curso", "nome_curso", "lista")])),
        ("Reservas por livro", _consulta(
            banco, "Reservas por livro (consulte por título ou ISBN)", SQL_RESERVAS_POR_LIVRO,
            agrupar=("titulo", "isbn"),
            filtros=[("Livro (título ou ISBN)", ("titulo", "isbn"), "texto"), ("Usuário", "usuario", "texto")])),
    ]


def _itens_admin(banco):
    itens = [("#", "Consultas")] + _consultas_acervo(banco) + _consultas_emprestimos(banco)
    itens += _consultas_cadastros(banco)
    itens += [
        ("#", "Operações"),
        ("Novo empréstimo", lambda m: EmprestimoFrame(m, banco)),
        ("Devolução", lambda m: DevolucaoFrame(m, banco)),
        ("Alterar empréstimo", lambda m: AlterarEmprestimoFrame(m, banco)),
        ("Gerenciar reservas", lambda m: ReservaFrame(m, banco)),
        ("#", "Cadastros"),
        ("Usuários e logins", lambda m: UsuarioFrame(m, banco)),
    ]
    itens += [(nome, _crud(banco, nome)) for nome in ENTIDADES]
    return itens


def _itens_bibliotecario(banco):
    itens = [("#", "Consultas")] + _consultas_acervo(banco) + _consultas_emprestimos(banco)
    itens += _consultas_cadastros(banco)
    itens += [
        ("#", "Empréstimos"),
        ("Novo empréstimo", lambda m: EmprestimoFrame(m, banco)),
        ("Devolução", lambda m: DevolucaoFrame(m, banco)),
        ("Alterar empréstimo", lambda m: AlterarEmprestimoFrame(m, banco)),
    ]
    return itens


def _itens_leitor(banco):
    return (
        [("#", "Consultas")] + _consultas_acervo(banco)
        + [("Meus empréstimos", _consulta(
            banco, "Meus empréstimos", SQL_MEUS_EMPRESTIMOS,
            filtros=[("Situação", "situacao", "lista")]))]
        + [("#", "Serviços"),
           ("Reservar livro", lambda m: ReservaLeitorFrame(m, banco)),
           ("Meu cadastro", lambda m: MeuCadastroFrame(m, banco))]
    )


FABRICAS = {
    "admin": _itens_admin,
    "bibliotecario": _itens_bibliotecario,
    "leitor": _itens_leitor,
}


def montar_painel(master, banco, perfil, ao_sair):
    return Painel(master, banco, perfil, FABRICAS[perfil](banco), ao_sair)
