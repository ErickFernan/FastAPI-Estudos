# from typing import AsyncGenerator

# from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

# from core.database import Session

# from typing import Generator, Optional
# from fastapi import Depends, HTTPException, status
# from jose import JWTError, jwt
# from sqlalchemy import select 
# from pydantic import BaseModel
# from core.auth import oauth2_schema
# from core.configs import settings
# from models.usuario_model import UsuarioModel


# class TokenData(BaseModel):
#     username: Optional[str] = None
    

# async def get_session() -> AsyncGenerator[AsyncSession, None]:
#     session: AsyncSession = Session()

#     try:
#         yield session
#     finally:
#         await session.close()


# async def get_current_user(db: Session = Depends(get_session), token: str = Depends(oauth2_schema)) -> UsuarioModel:
#     credential_exception: HTTPException = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail='Não foi possível autenticar a credencial',
#         headers={"WWW-Authenticate": "Bearer"},
#     )

#     try:
#         payload = jwt.decode(
#             token, 
#             settings.JWT_SECRET,
#             algorithms=[settings.ALGORITHM],
#             options={"verify_aud": False}
#         )

#         username = str = payload.get("sub")

#         if username is None:
#             raise credential_exception
        
#         token_data:TokenData = TokenData(username=username)
    
#     except JWTError:
#         raise credential_exception
    
#     async with db as session:
#         query = select(UsuarioModel).filter(UsuarioModel.id == int(token_data.username))
#         result = await session.execute(query)
#         usuario: UsuarioModel = result.scalars().unique().one_or_none()

#         if usuario is None:
#             raise credential_exception
        
#         return usuario



from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker # Mantenha 'AsyncSession'

from core.database import Session

from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy import select 
from pydantic import BaseModel
from core.auth import oauth2_schema
from core.configs import settings
from models.usuario_model import UsuarioModel


class TokenData(BaseModel):
    # O Pydantic V2 prefere 'Optional[str]' a 'str | None'
    username: Optional[str] = None
    

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    # Esta função está 100% CORRETA. Não mude nada.
    session: AsyncSession = Session()
    try:
        yield session
    finally:
        await session.close()


async def get_current_user(
        db: AsyncSession = Depends(get_session), # <--- CORREÇÃO 2
        token: str = Depends(oauth2_schema)
    ) -> UsuarioModel:
    
    credential_exception: HTTPException = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Não foi possível autenticar a credencial',
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET,
            algorithms=[settings.ALGORITHM],
            options={"verify_aud": False}
        )
        
        # <--- CORREÇÃO 3
        username: Optional[str] = payload.get("sub") 

        if username is None:
            raise credential_exception
        
        token_data: TokenData = TokenData(username=username)
    
    except JWTError:
        raise credential_exception
    
    # <--- CORREÇÃO 1
    # Removido o 'async with db as session:'. Usamos 'db' diretamente.
    
    # Esta lógica parece correta, assumindo que o 'sub' (que você chama de username)
    # é o ID do usuário (ex: "1", "2", etc.)
    query = select(UsuarioModel).filter(UsuarioModel.id == int(token_data.username))
    result = await db.execute(query) # Usando 'db'
    usuario: Optional[UsuarioModel] = result.scalars().unique().one_or_none()

    if usuario is None:
        raise credential_exception
    
    return usuario
