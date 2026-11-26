# Configurações do banco de dados 
DATABASE = "equipe556871"  
HOST_PADRAO = "localhost"
PORTA_PADRAO = "3306"
TITULO_APP = "Biblioteca Acadêmica — Equipe 556871"

# perfis fixos; o resto cai como leitor se estiver cadastrado (v_meu_cadastro)
PERFIS = {
    "admin": "admin",
    "bibliotecario": "bibliotecario",
}

NOMES_PERFIL = {
    "admin": "Administrador",
    "bibliotecario": "Bibliotecário",
    "leitor": "Usuário",
}

SENHA_INICIAL = "Leitor@123"