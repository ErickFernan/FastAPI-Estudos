from typing import Optional
from pydantic import BaseModel, HttpUrl, ConfigDict

# 1. O Schema BASE (Campos em comum)
class ArtigoSchemaBase(BaseModel):
    titulo: str
    descricao: str
    url_fonte: HttpUrl

# 2. Schema para CRIAÇÃO (Entrada da API)
# Herda da Base, não tem 'id' nem 'usuario_id'
class ArtigoSchemaCreate(ArtigoSchemaBase):
    pass # Não adiciona nada, pois o usuário só envia o básico

# 3. Schema para LEITURA (Saída da API)
# Herda da Base, mas ADICIONA os campos do banco
class ArtigoSchema(ArtigoSchemaBase):
    id: int
    usuario_id: int

    # Config para ler do modelo ORM (ArtigoModel)
    model_config = ConfigDict(from_attributes=True)

class ArtigoSchemaUpdate(BaseModel):
    titulo: Optional[str] = None
    descricao: Optional[str] = None
    url_fonte: Optional[HttpUrl] = None

    # Este ConfigDict é opcional, mas útil
    model_config = ConfigDict(from_attributes=True)