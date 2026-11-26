# Estrutura base das telas: cabeçalho, menu lateral e área de conteúdo
import customtkinter as ctk

from config import NOMES_PERFIL, TITULO_APP


class Painel(ctk.CTkFrame):
    def __init__(self, master, banco, perfil, itens, ao_sair):
        super().__init__(master, fg_color="transparent")
        self.cache, self.botoes, self.fabricas, self.atual = {}, {}, {}, None
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        cab = ctk.CTkFrame(self, height=52, corner_radius=0, fg_color="#1f4e79")
        cab.grid(row=0, column=0, columnspan=2, sticky="ew")
        cab.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(cab, text=TITULO_APP, font=("Segoe UI", 16, "bold"),
                     text_color="white").grid(row=0, column=0, sticky="w", padx=16, pady=10)
        quem = banco.cadastro["nome"] if banco.cadastro else banco.usuario
        ctk.CTkLabel(cab, text=f"Usuário: {quem} ({banco.usuario})   •   Perfil: {NOMES_PERFIL.get(perfil, perfil)}",
                     text_color="white").grid(row=0, column=1, padx=10)
        ctk.CTkButton(cab, text="Sair", width=70, fg_color="#c0392b", hover_color="#962d22",
                      command=ao_sair).grid(row=0, column=2, padx=12)

        lateral = ctk.CTkScrollableFrame(self, width=190, corner_radius=0)
        lateral.grid(row=1, column=0, sticky="ns")
        self.area = ctk.CTkFrame(self, fg_color="transparent")
        self.area.grid(row=1, column=1, sticky="nsew")

        primeiro = None
        for rotulo, fab in itens:
            if rotulo == "#":
                ctk.CTkLabel(lateral, text=fab.upper(), text_color="gray45",
                             font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=6, pady=(10, 2))
                continue
            if rotulo in self.botoes:
                raise ValueError(f"Rótulo de menu duplicado: {rotulo}")
            btn = ctk.CTkButton(lateral, text=rotulo, anchor="w", fg_color="transparent",
                                text_color=("gray10", "gray90"), hover_color=("gray78", "gray30"),
                                command=lambda r=rotulo: self.mostrar(r))
            btn.pack(fill="x", pady=1)
            self.botoes[rotulo], self.fabricas[rotulo] = btn, fab
            primeiro = primeiro or rotulo
        if primeiro:
            self.mostrar(primeiro)

    def mostrar(self, rotulo):
        for r, b in self.botoes.items():
            ativo = r == rotulo
            b.configure(fg_color="#1f6aa5" if ativo else "transparent",
                        text_color="white" if ativo else ("gray10", "gray90"))
        if self.atual is not None:
            self.atual.pack_forget()
        # Cria a tela só na primeira abertura e reaproveita depois
        if rotulo not in self.cache:
            self.cache[rotulo] = self.fabricas[rotulo](self.area)
        self.atual = self.cache[rotulo]
        self.atual.pack(fill="both", expand=True)
        if hasattr(self.atual, "ao_exibir"):
            self.atual.ao_exibir()
