# Componentes reutilizáveis: mensagens, tabela e combobox ligado ao banco
import tkinter as tk
from datetime import date, datetime
from decimal import Decimal
from tkinter import messagebox, ttk

import customtkinter as ctk

from db import ErroBD

ROTULOS = {
    "isbn": "ISBN", "titulo": "Título", "ano_lancamento": "Ano", "qtd_exemplares": "Exemplares",
    "disponiveis": "Disponíveis", "emprestados": "Emprestados", "autores": "Autores",
    "categoria": "Categoria", "subcategoria": "Subcategoria", "editora": "Editora",
    "num_exemplar": "Nº exemplar", "data_emprestimo": "Data empréstimo",
    "data_prevista_devolucao": "Prev. devolução", "data_devolucao": "Devolução",
    "valor_multa": "Multa (R$)", "id_emprestimo": "Nº empr.", "id_usuario": "ID usuário",
    "nome_curso": "Curso", "mat_siape": "SIAPE", "regime_trabalho": "Regime",
    "data_contratacao": "Contratação", "data_reserva": "Data reserva", "cod_curso": "Cód. curso",
    "cod_categoria": "Cód. categoria", "cod_subcategoria": "Cód. subcat.", "cod_editora": "Cód. editora",
    "cod_autor": "Cód. autor", "autor_principal": "Principal?", "max_emprestimos": "Máx. livros",
    "prazo_dias": "Prazo (dias)", "multa_dia": "Multa/dia (R$)", "data_ingresso": "Ingresso",
    "data_conclusao_prevista": "Conclusão prev.", "data_cadastro": "Cadastro",
    "data_cancelamento": "Cancelamento", "situacao": "Situação", "nome": "Nome", "email": "E-mail",
    "identificacao": "Matrícula/SIAPE", "telefones": "Telefones", "endereco": "Endereço",
    "usuario": "Usuário", "professor": "Professor", "autor": "Autor", "tipo": "Tipo",
    "curso": "Curso", "dias_atraso": "Dias de atraso", "multa_estimada": "Multa estimada (R$)",
    "nacionalidade": "Nacionalidade", "matricula": "Matrícula",
}


def rotulo_coluna(c):
    return ROTULOS.get(c, c.replace("_", " ").capitalize())


def formatar(v):
    if v is None:
        return ""
    if isinstance(v, Decimal):
        return f"{v:.2f}"
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, (bytes, bytearray)):
        return v.decode("utf-8", "replace")
    return str(v)


def erro(msg):
    messagebox.showerror("Erro", msg)


def aviso(msg):
    messagebox.showwarning("Atenção", msg)


def info(msg, titulo="Informação"):
    messagebox.showinfo(titulo, msg)


def confirmar(msg):
    return messagebox.askyesno("Confirmação", msg)


_estilo_ok = False


def _aplicar_estilo():
    global _estilo_ok
    if _estilo_ok:
        return
    s = ttk.Style()
    try:
        s.theme_use("clam")
    except tk.TclError:
        pass
    s.configure("Treeview", rowheight=26, font=("Segoe UI", 10),
                background="white", fieldbackground="white")
    s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#dfe7f1")
    s.map("Treeview", background=[("selected", "#1f6aa5")], foreground=[("selected", "white")])
    _estilo_ok = True


class Tabela(ctk.CTkFrame):
    # Tabela com rolagem 
    def __init__(self, master, altura=10):
        super().__init__(master, fg_color="transparent")
        _aplicar_estilo()
        self.tree = ttk.Treeview(self, show="headings", height=altura, selectmode="browse")
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.tree.tag_configure("grupo", font=("Segoe UI", 10, "bold"), background="#eef2f7")
        self.colunas, self.dados = [], {}

    def _preparar(self, colunas, agrupado):
        self.limpar()
        self.colunas = list(colunas)
        self.tree.configure(columns=self.colunas, show="tree headings" if agrupado else "headings")
        if agrupado:
            self.tree.heading("#0", text="Grupo")
            self.tree.column("#0", width=320, stretch=True)
        for c in self.colunas:
            self.tree.heading(c, text=rotulo_coluna(c))
            self.tree.column(c, width=110, minwidth=60, stretch=True)

    def _ajustar(self, linhas):
        # Ajusta a largura das colunas
        for i, c in enumerate(self.colunas):
            m = max([len(rotulo_coluna(c))] + [len(formatar(l[i])) for l in linhas[:200]])
            self.tree.column(c, width=min(max(80, m * 8 + 20), 340))

    def carregar(self, colunas, linhas):
        self._preparar(colunas, False)
        for lin in linhas:
            iid = self.tree.insert("", "end", values=[formatar(v) for v in lin])
            self.dados[iid] = dict(zip(self.colunas, lin))
        self._ajustar(linhas)

    def carregar_agrupado(self, colunas, grupos):
        # grupos: lista de (rotulo, linhas)
        self._preparar(colunas, True)
        todas = []
        for rotulo, linhas in grupos:
            pai = self.tree.insert("", "end", text=f"{rotulo}  ({len(linhas)})",
                                   open=True, tags=("grupo",))
            for lin in linhas:
                iid = self.tree.insert(pai, "end", values=[formatar(v) for v in lin])
                self.dados[iid] = dict(zip(self.colunas, lin))
                todas.append(lin)
        self._ajustar(todas)

    def limpar(self):
        self.tree.delete(*self.tree.get_children())
        self.dados = {}

    def selecionado(self):
        sel = self.tree.selection()
        return self.dados.get(sel[0]) if sel else None

    def ao_selecionar(self, cb):
        self.tree.bind("<<TreeviewSelect>>", lambda e: cb())


class ComboFK(ctk.CTkComboBox):
    # Combobox preenchido por um SELECT: primeiras colunas formam a chave, a última é o texto

    def __init__(self, master, banco, sql, **kw):
        super().__init__(master, values=[], state="readonly", **kw)
        self.banco, self.sql, self.mapa = banco, sql, {}
        self.recarregar()

    def recarregar(self):
        try:
            _, linhas = self.banco.consultar(self.sql)
        except ErroBD:
            linhas = []
        self.mapa = {}
        for r in linhas:
            chave = tuple(r[:-1])
            self.mapa[f"{' / '.join(str(x) for x in chave)} - {r[-1]}"] = chave
        self.configure(values=list(self.mapa))
        self.set("")

    def valor(self):
        # Retorna a tupla da chave escolhida ou None
        return self.mapa.get(self.get())

    def definir(self, chave):
        for rotulo, ch in self.mapa.items():
            if ch == tuple(chave):
                self.set(rotulo)
                return
        self.set("")
