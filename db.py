from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error

from config import DATABASE

class ErroBD(Exception):
    pass

MENSAGENS = {
    1044: "Acesso negado ao banco de dados para este usuário.",
    1045: "Usuário ou senha inválidos.",
    1049: f"Banco '{DATABASE}' não encontrado. Execute os scripts SQL antes.",
    1062: "Já existe um registro com esses dados (valor duplicado).",
    1142: "Seu perfil não tem permissão para executar esta operação.",
    1143: "Seu perfil não tem permissão para acessar esta informação.",
    1146: "Tabela ou visão inexistente. Execute os scripts SQL (criação, view_triggers e povoamento).",
    1305: "Procedure inexistente. Execute o script view_triggers.sql.",
    1370: "Seu perfil não tem permissão para executar esta operação.",
    1410: "Não foi possível criar o login do usuário no MySQL.",
    1396: "Não foi possível criar/alterar o login MySQL do usuário (operação de conta falhou).",
    1451: "Este registro está sendo usado por outros registros e não pode ser removido/alterado.",
    1452: "Referência inválida: o registro relacionado não existe.",
    2003: "Não foi possível conectar ao servidor MySQL (verifique servidor/porta e se o serviço está ativo).",
    3819: "Valor inválido: viola uma restrição (CHECK) da tabela.",
    4025: "Valor inválido: viola uma restrição (CHECK) da tabela.",
}

# converte o erro para a mensagem que ela significa
def traduzir(e):    
    errno = getattr(e, "errno", None)
    if errno == 1644:
        return e.msg
    return MENSAGENS.get(errno, getattr(e, "msg", str(e)))

# converte os campos para str
def _limpar(v):    
    return v.decode("utf-8") if isinstance(v, (bytes, bytearray)) else v

class Banco:
    def __init__(self):
        self.conn = None
        self.usuario = None
        self.cadastro = None  

    # abre a conexão com o MySQL
    def conectar(self, host, porta, usuario, senha):        
        try:
            self.conn = mysql.connector.connect(
                host=host, port=int(porta), user=usuario, password=senha,
                database=DATABASE, charset="utf8mb4", use_pure=True,
                autocommit=True, connection_timeout=8)
        except Error as e:
            raise ErroBD(traduzir(e)) from e
        except ValueError as e:
            raise ErroBD("Porta inválida.") from e
        self.usuario = usuario

    # fecha a conexão se estiver aberta
    def desconectar(self):        
        try:
            if self.conn:
                self.conn.close()
        finally:
            self.conn = None

     # roda um SELECT e devolve as colunas e as linhas
    def consultar(self, sql, params=()):       
        try:
            cur = self.conn.cursor()
            try:
                cur.execute(sql, params)
                colunas = [d[0] for d in cur.description]
                linhas = [tuple(_limpar(v) for v in r) for r in cur.fetchall()]
                return colunas, linhas
            finally:
                cur.close()
        except Error as e:
            raise ErroBD(traduzir(e)) from e

    def consultar_dicts(self, sql, params=()):
        colunas, linhas = self.consultar(sql, params)
        return [dict(zip(colunas, l)) for l in linhas]

    # roda INSERT/UPDATE/DELETE e devolve quantas linhas mudaram e o último id
    def executar(self, sql, params=()):        
        try:
            cur = self.conn.cursor()
            try:
                cur.execute(sql, params)
                return cur.rowcount, cur.lastrowid
            finally:
                cur.close()
        except Error as e:
            raise ErroBD(traduzir(e)) from e

    @contextmanager
    def transacao(self):
        cur = self.conn.cursor()
        try:
            self.conn.start_transaction()
            yield cur
            self.conn.commit()
        except Error as e:
            self.conn.rollback()
            raise ErroBD(traduzir(e)) from e
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()