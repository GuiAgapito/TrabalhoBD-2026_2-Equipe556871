import customtkinter as ctk

from config import TITULO_APP
from telas.login import TelaLogin
from telas.perfis import montar_painel

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.title(TITULO_APP)
        self.geometry("1280x760")
        self.minsize(1050, 620)
        self.atual = None
        self.banco = None
        self.mostrar_login()

    # troca o frame atual pelo novo
    def _trocar(self, frame):
        if self.atual is not None:
            self.atual.destroy()
        self.atual = frame
        frame.pack(fill="both", expand=True)

    # volta pra tela de login e desconecta do banco se preciso
    def mostrar_login(self):
        if self.banco:
            self.banco.desconectar()
            self.banco = None
        self._trocar(TelaLogin(self, self.entrar))

    # chamado quando o login dá certo: guarda a conexão e monta o painel do perfil
    def entrar(self, banco, perfil):
        self.banco = banco
        self._trocar(montar_painel(self, banco, perfil, self.mostrar_login))

if __name__ == "__main__":
    App().mainloop()