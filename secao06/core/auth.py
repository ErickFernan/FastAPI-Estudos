# from pytz import timezone

# from typing import Optional, List
# from datetime import datetime, timedelta


# from fastapi.security import OAuth2PasswordBearer

# from sqlalchemy import select
# from sqlalchemy.ext.asyncio import AsyncSession

# from jose import jwt

# from models.usuario_model import UsuarioModel
# from core.configs import settings
# from core.security import verificar_senha

# from pydantic import EmailStr

# oauth2_schema = OAuth2PasswordBearer(
#     tokenUrl=f"{settings.API_V1_STR}/usuarios/login"
# )

# async def autenticar(email: EmailStr, senha: str, db:AsyncSession) -> Optional[UsuarioModel]:
#     async with db as session:
#         query = select(UsuarioModel).filter(UsuarioModel.email == email)
#         result = await session.execute(query)
#         usuario: UsuarioModel = result.scalars().unique().one_or_none()

#         if not usuario:
#             return None

#         if not verificar_senha(senha, usuario.senha):
#             return None
        
#         return usuario


# def _criar_token(tipo_token: str, tempo_vida: timedelta, sub: str) -> str:
#     # https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3
#     payload = {}

#     sp = timezone('America/Sao_Paulo')
#     expira = datetime.now(tz=sp) + tempo_vida

#     payload["type"] = tipo_token
#     payload["exp"] = expira
#     payload["iat"] = datetime.now(tz=sp)
#     payload["sub"] = str(sub)

#     return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.ALGORITHM)

# def criar_token_acesso(sub: str) -> str:

#     return _criar_token(
#         tipo_token='access_token',
#         tempo_vida=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
#         sub=sub
#     )




# Import 'timezone' do 'datetime', em vez do pytz
from datetime import datetime, timedelta, timezone 
from typing import Optional

from fastapi.security import OAuth2PasswordBearer

# 'select' vem direto do 'sqlalchemy'
from sqlalchemy import select 
from sqlalchemy.ext.asyncio import AsyncSession

from jose import jwt

from models.usuario_model import UsuarioModel
from core.configs import settings
from core.security import verificar_senha

from pydantic import EmailStr

# Isto está perfeito
oauth2_schema = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/usuarios/login"
)


async def autenticar(email: EmailStr, senha: str, db: AsyncSession) -> Optional[UsuarioModel]:
    
    # <--- CORREÇÃO 1: Removido o 'async with db as session:'
    # A variável 'db' injetada já é a sessão pronta para uso.
    
    query = select(UsuarioModel).filter(UsuarioModel.email == email)
    result = await db.execute(query) # Usamos 'db' diretamente
    
    # Adicionado 'Optional' para clareza
    usuario: Optional[UsuarioModel] = result.scalars().unique().one_or_none()

    if not usuario:
        return None

    if not verificar_senha(senha, usuario.senha):
        return None
    
    return usuario


def _criar_token(tipo_token: str, tempo_vida: timedelta, sub: str) -> str:
    # https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3
    payload = {}

    # <--- CORREÇÃO 2: Usando UTC para tokens JWT
    # É a prática padrão e mais robusta usar o Tempo Universal Coordenado (UTC).
    # O 'datetime.now(timezone.utc)' substitui o 'datetime.now(tz=sp)' do pytz.
    
    agora = datetime.now(timezone.utc)
    expira = agora + tempo_vida

    payload["type"] = tipo_token
    payload["exp"] = expira
    payload["iat"] = agora  # 'iat' (Issued At) também deve ser UTC
    payload["sub"] = str(sub)

    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


# Esta função já estava correta
def criar_token_acesso(sub: str) -> str:
    return _criar_token(
        tipo_token='access_token',
        tempo_vida=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        sub=sub
    )