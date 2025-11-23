from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey
from core.database import Base


class ArtigoModel(Base):
    __tablename__ = 'artigos'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(256))
    url_fonte: Mapped[str] = mapped_column(String(256))
    descricao: Mapped[str] = mapped_column(String(256))
    usuario_id: Mapped[int] = mapped_column(Integer, ForeignKey('usuarios.id'))
    criador = relationship("UsuarioModel", back_populates='artigos', lazy='joined') # O Curso usa esse joined, mas não é uma boa prática deixar ele como padrão, por questões de perfomance devo usar no get mas nos outros modelos não tem necessidade o ideal é deixar o lazy=select no get usar o joinedload(), desta forma não precisa ficar usando o noload
