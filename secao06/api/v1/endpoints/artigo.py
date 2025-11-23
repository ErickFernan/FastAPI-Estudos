from typing import List, Optional

from fastapi import APIRouter, status, Depends, HTTPException, Response

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import noload, joinedload

from models.artigo_model import ArtigoModel
from models.usuario_model import UsuarioModel
from schemas.artigo_schema import ArtigoSchema, ArtigoSchemaCreate, ArtigoSchemaUpdate

from core.deps import get_session, get_current_user


router = APIRouter()

# 1. RESPONSE_MODEL = ArtigoSchema (para retornar o ID)
@router.post('/', status_code=status.HTTP_201_CREATED, response_model=ArtigoSchema)
async def post_artigo(
    artigo: ArtigoSchemaCreate, # 2. BODY = ArtigoSchemaCreate (só o necessário)
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user)
):
    
    # Cria o modelo manualmente, associando o ID do usuário logado
    novo_artigo = ArtigoModel(
        titulo=artigo.titulo,
        descricao=artigo.descricao,
        url_fonte=str(artigo.url_fonte), # Converte HttpUrl para string
        usuario_id=usuario_logado.id # Pega o ID do usuário do token
    )
    
    db.add(novo_artigo)
    await db.commit()
    
    # 3. REFRESH (para pegar o ID gerado pelo banco)
    await db.refresh(novo_artigo) 
    
    return novo_artigo # Agora 'novo_artigo' tem o ID e será validado pelo ArtigoSchema


@router.get('/', response_model=List[ArtigoSchema])
async def get_artigos(db: AsyncSession = Depends(get_session)):
    
    # 1. REMOVA a linha 'async with db as session:'
    
    query = select(ArtigoModel)
    # 2. USE 'db' diretamente
    result = await db.execute(query) 
    
    # 3. Mantenha esta lógica, está correta.
    # O .unique() é bom porque seu modelo tem um 'lazy="joined"'
    artigos: List[ArtigoModel] = result.scalars().unique().all()
    
    return artigos


@router.get('/{artigo_id}', response_model=ArtigoSchema)
async def get_artigo(artigo_id: int, db: AsyncSession = Depends(get_session)):
    
    query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id).options(joinedload(ArtigoModel.criador).noload(UsuarioModel.artigos))

    result = await db.execute(query) 
    
    artigo: ArtigoModel = result.scalars().one_or_none()
    
    if artigo:
        return artigo
    else:
        raise HTTPException(detail='Artigo não encontrado', status_code=status.HTTP_404_NOT_FOUND)
    
        
@router.put('/{artigo_id}', response_model=ArtigoSchema, status_code=status.HTTP_202_ACCEPTED)
async def put_artigo(
    artigo_id: int, 
    artigo_update: ArtigoSchemaCreate, # 1. Recebe o 'body' com os dados de atualização
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user) # 2. Pega o usuário logado
):
    
    # 3. Busca o artigo no banco
    query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id).options(joinedload(ArtigoModel.criador).noload(UsuarioModel.artigos))
    result = await db.execute(query)
    artigo_db: Optional[ArtigoModel] = result.scalars().one_or_none()
    
    # 4. Se não existir, levanta 404
    if not artigo_db:
        raise HTTPException(
            detail='Artigo não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # 5. [SEGURANÇA] Verifica se o usuário logado é o dono do artigo
    if artigo_db.usuario_id != usuario_logado.id:
        raise HTTPException(
            detail='Não tem permissão para modificar este artigo',
            status_code=status.HTTP_403_FORBIDDEN # 403 Proibido
        )
    
    # 6. Atualiza os dados do objeto do banco
    artigo_db.titulo = artigo_update.titulo
    artigo_db.descricao = artigo_update.descricao
    artigo_db.url_fonte = str(artigo_update.url_fonte)
    
    # 7. Salva as mudanças
    await db.commit()
    await db.refresh(artigo_db)
    
    return artigo_db


@router.patch('/{artigo_id}', response_model=ArtigoSchema, status_code=status.HTTP_200_OK)
async def patch_artigo(
    artigo_id: int, 
    artigo_update: ArtigoSchemaUpdate, # 1. Recebe o schema de ATUALIZAÇÃO
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user)
):
    
    # 2. Busca o artigo no banco (lógica idêntica ao PUT/DELETE)
    query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id).options(joinedload(ArtigoModel.criador).noload(UsuarioModel.artigos))
    result = await db.execute(query)
    artigo_db: Optional[ArtigoModel] = result.scalars().one_or_none()
    
    if not artigo_db:
        raise HTTPException(
            detail='Artigo não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # 3. [SEGURANÇA] Verifica o dono (lógica idêntica ao PUT/DELETE)
    if artigo_db.usuario_id != usuario_logado.id:
        raise HTTPException(
            detail='Não tem permissão para modificar este artigo',
            status_code=status.HTTP_403_FORBIDDEN
        )
    
    # 4. [A MÁGICA] Aplica a atualização parcial
    
    # Pega os dados do Pydantic, mas *exclui* campos que não foram enviados
    update_data = artigo_update.model_dump(exclude_unset=True)
    
    # Itera sobre os dados enviados e atualiza o objeto do banco
    for key, value in update_data.items():
        # Converte HttpUrl para string antes de salvar
        if key == 'url_fonte':
            value = str(value)
        setattr(artigo_db, key, value)
    
    # 5. Salva as mudanças
    await db.commit()
    await db.refresh(artigo_db)
    
    return artigo_db


@router.delete('/{artigo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_artigo(
    artigo_id: int,
    db: AsyncSession = Depends(get_session),
    usuario_logado: UsuarioModel = Depends(get_current_user) # 1. Pega o usuário logado
):
    
    # 2. Busca o artigo no banco
    query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id).options(joinedload(ArtigoModel.criador).noload(UsuarioModel.artigos))
    result = await db.execute(query)
    artigo_db: Optional[ArtigoModel] = result.scalars().one_or_none()
    
    # 3. Se não existir, levanta 404
    if not artigo_db:
        raise HTTPException(
            detail='Artigo não encontrado', 
            status_code=status.HTTP_404_NOT_FOUND
        )
        
    # 4. [SEGURANÇA] Verifica se o usuário logado é o dono do artigo
    if artigo_db.usuario_id != usuario_logado.id:
        raise HTTPException(
            detail='Não tem permissão para excluir este artigo',
            status_code=status.HTTP_403_FORBIDDEN # 403 Proibido
        )
    
    # 5. Deleta o artigo do banco
    await db.delete(artigo_db)
    await db.commit()
    
    # 6. Retorna uma resposta vazia (padrão 204)
    return Response(status_code=status.HTTP_204_NO_CONTENT)