# CRUD guiado por entidades.py

from decimal import Decimal, InvalidOperation

import customtkinter as ctk

from db import ErroBD
from util import parse_data, parse_datahora
from telas.widgets import ComboFK, Tabela, aviso, confirmar, erro, formatar, info


class CrudFrame(ctk.CTkFrame):
    def __init__(self, master, banco, spec):
        super().__init__(master, fg_color="transparent")
        self.banco, self.spec = banco, spec
        self.campos, self.pk = spec["campos"], spec["pk"]
        self.original = None
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self, text=spec["titulo"], font=("Segoe UI", 18, "bold")).grid(
            row=0, column=0, sticky="w", padx=12, pady=(10, 4))
        self.tabela = Tabela(self, altura=9)
        self.tabela.grid(row=1, column=0, sticky="nsew", padx=12)
        self.tabela.ao_selecionar(self._ao_selecionar)

        form = ctk.CTkFrame(self)
        form.grid(row=2, column=0, sticky="ew", padx=12, pady=8)
        self.w = []
        for i, f in enumerate(self.campos):
            r, c = divmod(i, 3)
            form.grid_columnconfigure(c, weight=1)
            cel = ctk.CTkFrame(form, fg_color="transparent")
            cel.grid(row=r, column=c, padx=8, pady=3, sticky="ew")
            chave = " [chave]" if any(x in self.pk for x in f["cols"]) else ""
            ctk.CTkLabel(cel, text=f["rotulo"] + chave).pack(anchor="w")
            w = self._criar(cel, f)
            w.pack(fill="x")
            self.w.append(w)

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=3, column=0, sticky="ew", padx=12, pady=(0, 6))
        ctk.CTkButton(barra, text="Inserir", width=100, command=lambda: self._rodar(self.inserir)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Alterar", width=100, command=lambda: self._rodar(self.alterar)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Remover", width=100, fg_color="#c0392b", hover_color="#962d22",
                      command=lambda: self._rodar(self.remover)).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Limpar", width=100, fg_color="gray50", hover_color="gray40",
                      command=self.limpar).pack(side="left", padx=4)
        ctk.CTkButton(barra, text="Atualizar lista", width=120, fg_color="gray50", hover_color="gray40",
                      command=self.carregar).pack(side="left", padx=4)
        ctk.CTkLabel(barra, text="Na alteração, campos [chave] não são modificados (remova e insira de novo).",
                     text_color="gray45").pack(side="right", padx=6)

    def _criar(self, pai, f):
        # Cria o widget adequado para o tipo do campo
        t = f["tipo"]
        if t == "fk":
            return ComboFK(pai, self.banco, f["sql"])
        if t == "enum":
            w = ctk.CTkComboBox(pai, values=f["opcoes"], state="readonly")
            w.set(f["opcoes"][0])
            return w
        if t == "bool":
            return ctk.CTkCheckBox(pai, text="Sim")
        dica = "(automático)" if f.get("auto") or f.get("somente_leitura") else \
            {"data": "AAAA-MM-DD", "datahora": "AAAA-MM-DD HH:MM"}.get(t, "")
        return ctk.CTkEntry(pai, placeholder_text=dica)

    def _ler(self, f, w):
        # Converte o valor do widget para o tipo esperado no banco
        t = f["tipo"]
        if t == "fk":
            return w.valor()
        if t == "bool":
            return int(w.get())
        txt = w.get().strip()
        if txt == "":
            return None
        try:
            if t == "int":
                return int(txt)
            if t == "decimal":
                return Decimal(txt.replace(",", "."))
            if t == "data":
                return parse_data(txt)
            if t == "datahora":
                return parse_datahora(txt)
        except (ValueError, InvalidOperation):
            raise ValueError(f"Valor inválido no campo '{f['rotulo']}'.")
        return txt

    def _escrever(self, f, w, linha):
        # Preenche o widget com os dados da linha selecionada
        t, col = f["tipo"], f["cols"][0]
        if t == "fk":
            w.definir(tuple(linha[c] for c in f["cols"]))
        elif t == "bool":
            w.select() if linha[col] else w.deselect()
        elif t == "enum":
            w.set(str(linha[col]))
        else:
            w.delete(0, "end")
            if linha[col] is not None:
                w.insert(0, formatar(linha[col]))

    def limpar(self):
        # Limpa os campos e desmarca a linha selecionada
        self.original = None
        for f, w in zip(self.campos, self.w):
            t = f["tipo"]
            if t == "fk":
                w.set("")
            elif t == "bool":
                w.deselect()
            elif t == "enum":
                w.set(f["opcoes"][0])
            else:
                w.delete(0, "end")
        self.tabela.tree.selection_remove(self.tabela.tree.selection())

    def _ao_selecionar(self):
        linha = self.tabela.selecionado()
        if not linha:
            return
        self.original = linha
        for f, w in zip(self.campos, self.w):
            self._escrever(f, w, linha)

    def ao_exibir(self):
        self.carregar()

    def carregar(self):
        try:
            for f, w in zip(self.campos, self.w):
                if f["tipo"] == "fk":
                    w.recarregar()
            cols, linhas = self.banco.consultar(self.spec["listar"])
            self.tabela.carregar(cols, linhas)
        except ErroBD as e:
            erro(str(e))
        self.original = None

    def _rodar(self, fn):
        try:
            fn()
        except ValueError as e:
            aviso(str(e))
        except ErroBD as e:
            erro(str(e))

    def inserir(self):
        cols, vals = [], []
        for f, w in zip(self.campos, self.w):
            if f.get("somente_leitura"):
                continue
            v = self._ler(f, w)
            if v is None:
                if f.get("auto"):
                    continue
                if f.get("obrig", True):
                    raise ValueError(f"Preencha o campo '{f['rotulo']}'.")
                cols.append(f["cols"][0]); vals.append(None)
            elif f["tipo"] == "fk":
                cols += f["cols"]; vals += list(v)
            else:
                cols.append(f["cols"][0]); vals.append(v)
        sql = f"INSERT INTO {self.spec['tabela']} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})"
        self.banco.executar(sql, vals)
        info("Registro inserido com sucesso.")
        self.carregar()
        self.limpar()

    def alterar(self):
        if not self.original:
            raise ValueError("Selecione um registro na tabela para alterar.")
        sets, vals = [], []
        for f, w in zip(self.campos, self.w):
            # Não altera campos somente_leitura nem colunas da chave primária
            if f.get("somente_leitura") or any(c in self.pk for c in f["cols"]):
                continue
            v = self._ler(f, w)
            if v is None and f.get("obrig", True) and not f.get("auto"):
                raise ValueError(f"Preencha o campo '{f['rotulo']}'.")
            if f["tipo"] == "fk":
                for c, x in zip(f["cols"], v):
                    sets.append(f"{c} = %s"); vals.append(x)
            else:
                sets.append(f"{f['cols'][0]} = %s"); vals.append(v)
        if not sets:
            raise ValueError("Esta entidade só possui campos de chave: remova o registro e insira novamente.")
        where = " AND ".join(f"{c} = %s" for c in self.pk)
        vals += [self.original[c] for c in self.pk]
        self.banco.executar(f"UPDATE {self.spec['tabela']} SET {', '.join(sets)} WHERE {where}", vals)
        info("Registro alterado com sucesso.")
        self.carregar()
        self.limpar()

    def remover(self):
        if not self.original:
            raise ValueError("Selecione um registro na tabela para remover.")
        if not confirmar("Deseja realmente remover o registro selecionado?"):
            return
        where = " AND ".join(f"{c} = %s" for c in self.pk)
        self.banco.executar(f"DELETE FROM {self.spec['tabela']} WHERE {where}",
                            [self.original[c] for c in self.pk])
        info("Registro removido com sucesso.")
        self.carregar()
        self.limpar()
