from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, Boolean
from core.database import Base


class UsuarioModel(Base):
    __tablename__ = 'usuarios'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(256), nullable=True)
    sobrenome: Mapped[str] = mapped_column(String(256), nullable=True)
    email: Mapped[str] = mapped_column(String(256), index=True, nullable=False, unique=True)
    senha: Mapped[str] = mapped_column(String(256), nullable=False)
    eh_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    artigos  = relationship("ArtigoModel", cascade="all,delete-orphan", back_populates="criador", uselist=True, lazy="joined")# O Curso usa esse joined, mas não é uma boa prática deixar ele como padrão, por questões de perfomance devo usar no get mas nos outros modelos não tem necessidade o ideal é deixar o lazy=select no get usar o joinedload(), desta forma não precisa ficar usando o noload

# NOTA DE REATORAÇÃO (FUTURO):
# lazy="joined" como padrão é uma má prática. Causa 3 problemas:
# 1. Over-fetching: Carrega dados (JOIN) desnecessários em rotas POST, PATCH, DELETE.
# 2. Erro 500: Quebra o .one_or_none() por causa dos JOINs (exige .unique() ou .noload()).
# 3. JOINs Circulares: (Como vimos no GET /artigos/{id}).
#
# A SOLUÇÃO CORRETA:
# 1. Remover o lazy="joined" (deixando o padrão 'select').
# 2. Adicionar .options(joinedload(ArtigoModel.criador)) explicitamente SÓ nas rotas GET.
# Isso torna a API mais rápida e limpa todo o código de .noload() e .unique().