from typing import Optional, List
# HttpUrl não estava sendo usado, removi
from pydantic import BaseModel, ConfigDict, EmailStr

from schemas.artigo_schema import ArtigoSchema


# 1. Base: Campos comuns de input
class UsuarioSchemaBase(BaseModel):
    nome: str
    sobrenome: str
    email: EmailStr
    eh_admin: bool = False


# 2. Create: Para criar um novo usuário (recebe senha)
class UsuarioSchemaCreate(UsuarioSchemaBase):
    senha: str


# 3. Read (Padrão): O que a API retorna (tem ID, não tem senha)
class UsuarioSchema(UsuarioSchemaBase):
    id: int

    # Config para ler do modelo (antigo orm_mode)
    model_config = ConfigDict(from_attributes=True)


# 4. Read (Completo): Retorna o usuário E seus artigos
class UsuarioSchemaArtigos(UsuarioSchema):
    # Herda de UsuarioSchema, então já tem id, nome, email, etc.
    artigos: List[ArtigoSchema] = []


# 5. Update (PATCH): Para atualizar um usuário (todos os campos opcionais)
class UsuarioSchemaUpdate(BaseModel):
    nome: Optional[str] = None
    sobrenome: Optional[str] = None
    email: Optional[EmailStr] = None
    senha: Optional[str] = None
    eh_admin: Optional[bool] = None
    