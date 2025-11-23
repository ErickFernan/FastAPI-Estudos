from passlib.context import CryptContext
# Depois ler mais sobre a bbt passlib


CRIPTO = CryptContext(schemes=['bcrypt'], deprecated='auto')


def verificar_senha(senha: str, hash_senha: str) -> bool:
    """
    Função para verificar s ea senha está correta, comparando a senha em texto puro, 
    informada pelo usuário, e o hash da senha que estará salvo no banco de dados durante
    a criação da conta.
    """
    return CRIPTO.verify(senha, hash_senha)

def gerar_hash_senha(senha: str) -> str:
    """
    Função que gera e retona o hash da senha
    """
    return CRIPTO.hash(senha)
