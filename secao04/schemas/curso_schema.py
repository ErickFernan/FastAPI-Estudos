#ANTIGO

# from typing import Optional

# from pydantic import BaseModel as SCBaseModel


# class BaseModel(SCBaseModel, orm_mode=True):
#     id: Optional[int] = None
#     titulo: str
#     aulas: int
#     horas: int

#     class Config:
#         orm_mode = True



from typing import Optional
from pydantic import BaseModel, ConfigDict # Importe ConfigDict

# O nome da classe no FastAPI/Pydantic deve ser o BaseModel
# Renomeie SCBaseModel para BaseModel se for uma importação
class CursoSchema(BaseModel):
    # Pydantic V2: Usamos model_config e from_attributes
    model_config = ConfigDict(from_attributes=True)
    
    id: Optional[int] = None
    titulo: str
    aulas: int
    horas: int
        