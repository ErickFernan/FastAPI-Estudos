from typing import List, Optional, Any

from fastapi import APIRouter, status, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import noload

from models.usuario_model import UsuarioModel

# Importando todos os schemas que vamos usar
from schemas.usuario_schema import (
    UsuarioSchema, 
    UsuarioSchemaCreate, 
    UsuarioSchemaUpdate, 
    UsuarioSchemaArtigos
)

from core.deps import get_session, get_current_user
from core.security import gerar_hash_senha
from core.auth import autenticar, criar_token_acesso


router = APIRouter()


# ## POST /signup ##
# Rota para criar um novo usuário (Cadastro)
@router.post('/signup', status_code=status.HTTP_201_CREATED, response_model=UsuarioSchema)
async def post_usuario(
    usuario: UsuarioSchemaCreate,
    db: AsyncSession = Depends(get_session)
):
    
    # 1. Checa se o e-mail já existe
    query = select(UsuarioModel).filter(UsuarioModel.email == usuario.email).options(noload(UsuarioModel.artigos))
    result = await db.execute(query)
    usuario_existente: Optional[UsuarioModel] = result.scalars().one_or_none()
    
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Já existe um usuário com este e-mail.'
        )

    # 2. Cria o novo usuário com a senha criptografada
    novo_usuario = UsuarioModel(
        nome=usuario.nome,
        sobrenome=usuario.sobrenome,
        email=usuario.email, 
        senha=gerar_hash_senha(usuario.senha), # Hash da senha
        eh_admin=usuario.eh_admin
    )
    
    # 3. Salva no banco
    db.add(novo_usuario)
    await db.commit()
    await db.refresh(novo_usuario) 
    
    return novo_usuario 


# ## POST /login ##
# Rota para autenticar e retornar um token JWT
@router.post('/login', status_code=status.HTTP_200_OK)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_session)
):
    # 1. Autentica o usuário (username=email, password)
    usuario = await autenticar(
        email=form_data.username, 
        senha=form_data.password, 
        db=db
    )
    
    # 2. Se falhar, levanta erro
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='E-mail ou senha incorretos.'
        )
    
    # 3. Se sucesso, cria o token (passando o ID do usuário)
    token = criar_token_acesso(sub=str(usuario.id))
    
    return JSONResponse(
        content={"access_token": token, "token_type": "bearer"},
        status_code=status.HTTP_200_OK
    )


# ## GET /logado ##
# Rota para buscar o próprio usuário logado (o "Quem sou eu?")
@router.get('/logado', response_model=UsuarioSchema)
async def get_logado(usuario_logado: UsuarioModel = Depends(get_current_user)):
    # A dependência 'get_current_user' já faz todo o trabalho de 
    # pegar o token, validar e buscar o usuário no banco.
    return usuario_logado


# ## GET / ##
# Rota para listar todos os usuários
@router.get('/', response_model=List[UsuarioSchema])
async def get_usuarios(db: AsyncSession = Depends(get_session)):
        
    query = select(UsuarioModel)
    result = await db.execute(query) 
    
    # Usamos .unique() por causa do lazy='joined' nos Artigos, para evitar duplicatas
    usuarios: List[UsuarioModel] = result.scalars().unique().all()
    
    return usuarios


# ## GET /{usuario_id} ##
# Rota para buscar um usuário específico por ID (e seus artigos)
@router.get('/{usuario_id}', response_model=UsuarioSchemaArtigos)
async def get_usuario(usuario_id: int, db: AsyncSession = Depends(get_session)):
    
    query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
    result = await db.execute(query) 
    
    # .unique() é importante aqui por causa do 'lazy="joined"'
    usuario: Optional[UsuarioModel] = result.scalars().unique().one_or_none()
    
    if usuario:
        return usuario
    else:
        raise HTTPException(detail='Usuario não encontrado', status_code=status.HTTP_404_NOT_FOUND)
    

# ## PUT /{usuario_id} ##
# Rota para ATUALIZAÇÃO TOTAL (substituição)
@router.put('/{usuario_id}', response_model=UsuarioSchema, status_code=status.HTTP_202_ACCEPTED)
async def put_usuario(
    usuario_id: int, 
    usuario_update: UsuarioSchemaCreate, # PUT usa o schema de Criação (exige todos os campos)
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user)
):
    
    # 1. Busca o usuário no banco
    query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
    result = await db.execute(query)
    usuario_db: Optional[UsuarioModel] = result.scalars().one_or_none()
    
    # 2. Se não existir, levanta 404
    if not usuario_db:
        raise HTTPException(
            detail='Usuario não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # 3. [SEGURANÇA]
    # Um usuário só pode editar a si mesmo, a menos que seja um admin.
    if usuario_db.id != usuario_logado.id and not usuario_logado.eh_admin:
        raise HTTPException(
            detail='Não tem permissão para modificar este usuário',
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # 4. Lógica do PUT (Substituição total)
    usuario_db.nome = usuario_update.nome
    usuario_db.sobrenome = usuario_update.sobrenome
    usuario_db.email = usuario_update.email
    usuario_db.senha = gerar_hash_senha(usuario_update.senha) # Senha é re-hasheada
    usuario_db.eh_admin = usuario_update.eh_admin
    
    # 5. Salva e retorna
    await db.commit()
    await db.refresh(usuario_db)
    
    return usuario_db


# ## PATCH /{usuario_id} ##
# Rota para ATUALIZAÇÃO PARCIAL
@router.patch('/{usuario_id}', response_model=UsuarioSchema, status_code=status.HTTP_202_ACCEPTED)
async def patch_usuario(
    usuario_id: int, 
    usuario_update: UsuarioSchemaUpdate,
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user)
):
    
    # 2. [CORREÇÃO] Ajuste a query para NÃO CARREGAR os artigos
    query = (
        select(UsuarioModel)
        .filter(UsuarioModel.id == usuario_id)
        .options(noload(UsuarioModel.artigos)) # <-- NÃO FAÇA O JOIN
    )
    
    result = await db.execute(query)
    
    # 3. Agora o .one_or_none() funciona sem o .unique()
    usuario_db: Optional[UsuarioModel] = result.scalars().one_or_none()
    
    # 4. Se não existir, levanta 404 (Isso já estava funcionando)
    if not usuario_db:
        raise HTTPException(
            detail='Usuario não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # O resto do seu código de segurança e atualização continua o mesmo...
    if usuario_db.id != usuario_logado.id and not usuario_logado.eh_admin:
        raise HTTPException(
            detail='Não tem permissão para modificar este usuário',
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # 4. Lógica do PATCH (Atualização parcial)
    # Pega apenas os campos que o usuário enviou
    update_data = usuario_update.model_dump(exclude_unset=True)

    # Itera e atualiza apenas os campos enviados
    for key, value in update_data.items():
        if key == 'senha': # Se a senha foi enviada, gere o hash
            setattr(usuario_db, key, gerar_hash_senha(value))
        else:
            setattr(usuario_db, key, value)
    
    # 5. Salva e retorna
    await db.commit()
    await db.refresh(usuario_db)
    
    return usuario_db


# ## DELETE /{usuario_id} ##
# Rota para deletar um usuário
@router.delete('/{usuario_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_usuario(
    usuario_id: int,
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user)
):
    
    # 1. Busca o usuário no banco
    query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id).options(noload(UsuarioModel.artigos)) # <-- NÃO FAÇA O JOIN
    result = await db.execute(query)
    usuario_db: Optional[UsuarioModel] = result.scalars().one_or_none()
    
    # 2. Se não existir, levanta 404
    if not usuario_db:
        raise HTTPException(
            detail='Usuario não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # 3. [SEGURANÇA] (Mesma regra do PUT)
    if usuario_db.id != usuario_logado.id and not usuario_logado.eh_admin:
        raise HTTPException(
            detail='Não tem permissão para excluir este usuário',
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # 4. Deleta do banco
    await db.delete(usuario_db)
    await db.commit()
    
    # 5. Retorna 204 (sem conteúdo)
    return Response(status_code=status.HTTP_204_NO_CONTENT)