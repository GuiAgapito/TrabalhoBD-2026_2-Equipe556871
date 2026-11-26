# Tela inicial de login no MySQL
import customtkinter as ctk

from config import HOST_PADRAO, PORTA_PADRAO, PERFIS, TITULO_APP
from db import Banco, ErroBD


class TelaLogin(ctk.CTkFrame):
    def __init__(self, master, ao_entrar):
        super().__init__(master, fg_color="transparent")
        self.ao_entrar = ao_entrar

        card = ctk.CTkFrame(self, width=420, corner_radius=14)
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="📚", font=("Segoe UI Emoji", 44)).pack(pady=(24, 0))
        ctk.CTkLabel(card, text=TITULO_APP, font=("Segoe UI", 18, "bold")).pack(padx=30)
        ctk.CTkLabel(card, text="Acesso ao banco de dados", text_color="gray40").pack()
        ctk.CTkLabel(card, text="Usuários da biblioteca: login = matrícula/SIAPE",
                     text_color="gray50", font=("Segoe UI", 10)).pack(pady=(0, 14))

        self.usuario = ctk.CTkEntry(card, width=300, placeholder_text="Usuário")
        self.usuario.pack(pady=5)
        self.senha = ctk.CTkEntry(card, width=300, placeholder_text="Senha", show="•")
        self.senha.pack(pady=5)

        srv = ctk.CTkFrame(card, fg_color="transparent")
        srv.pack(pady=5)
        self.host = ctk.CTkEntry(srv, width=205, placeholder_text="Servidor")
        self.host.insert(0, HOST_PADRAO)
        self.host.pack(side="left", padx=(0, 6))
        self.porta = ctk.CTkEntry(srv, width=89, placeholder_text="Porta")
        self.porta.insert(0, PORTA_PADRAO)
        self.porta.pack(side="left")

        self.msg = ctk.CTkLabel(card, text="", text_color="#c0392b", wraplength=300)
        self.msg.pack(pady=(6, 0))
        self.btn = ctk.CTkButton(card, text="Entrar", width=300, height=38, command=self.entrar)
        self.btn.pack(pady=(8, 24), padx=30)

        for w in (self.usuario, self.senha, self.host, self.porta):
            w.bind("<Return>", lambda e: self.entrar())
        self.usuario.focus_set()

    def entrar(self):
        usuario, senha = self.usuario.get().strip(), self.senha.get()
        if not usuario:
            self.msg.configure(text="Informe o usuário.")
            return
        banco = Banco()
        try:
            banco.conectar(self.host.get().strip() or HOST_PADRAO,
                           self.porta.get().strip() or PORTA_PADRAO, usuario, senha)
        except ErroBD as e:
            self.msg.configure(text=str(e))
            return
        perfil = PERFIS.get(usuario.lower())
        if perfil is None:
            # Se não for admin nem bibliotecário, busca como leitor em v_meu_cadastro
            try:
                cadastro = banco.consultar_dicts(
                    "SELECT id_usuario, nome, tipo, identificacao, situacao FROM v_meu_cadastro")
            except ErroBD:
                cadastro = []
            if not cadastro:
                banco.desconectar()
                self.msg.configure(text="Este login do MySQL não possui perfil na aplicação "
                                        "(use Admin, bibliotecario ou a matrícula/SIAPE de um usuário cadastrado).")
                return
            banco.cadastro = cadastro[0]
            perfil = "leitor"
        self.ao_entrar(banco, perfil)
