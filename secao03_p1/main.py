from fastapi import FastAPI, HTTPException, status, Response, Path, Query, Header, Depends

from typing import Optional, List, Any, Dict

from models import Curso, cursos


from time import sleep


def fake_db():
    try:
        print("Abrindo conexão com o banco de dados")
        sleep(1)
    finally:
        print("Fechando conexão com o banco de dados")
        sleep(1)


app = FastAPI(
    title="Mudei o nome do título",
    version="0.11.11",
    description="Estudo de FastAPI"
    )

@app.get("/cursos", 
         description="Retorna todos os cursos ou uma lista vazia", 
         summary="Retorna todos os cursos",
         response_model=List[Curso],
         response_description="Cursos encontrados com sucesso"
        )
async def get_cursos(db: Any = Depends(fake_db)):
    return cursos

@app.get("/cursos/{curso_id}")
async def get_curso(curso_id: int = Path(title="ID do Curso", description="Deve ser entre 1 e 2", gt=0, lt=3), db: Any = Depends(fake_db)):
    try:
        curso = cursos[curso_id]
        return curso
    except KeyError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Curso não encontrado")
    
@app.post('/cursos', 
          status_code=status.HTTP_201_CREATED,
          response_model=Curso
          )
async def post_curso(curso: Curso, db: Any = Depends(fake_db)):
    next_id: int = len(cursos) + 1
    curso.id = next_id

    cursos.append(curso)

    return curso

@app.put('/cursos/{curso_id}')
async def put_curso(curso_id: int, curso: Curso, db: Any = Depends(fake_db)):
    if curso_id in cursos:
        cursos[curso_id] = curso

        return curso
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nãoexiste curso com este id")
    
@app.delete('/cursos/{curso_id}')
async def delete_curso(curso_id: int, db: Any = Depends(fake_db)):
    if curso_id in cursos:
        del cursos[curso_id]
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nãoexiste curso com este id")

@app.get('/calculadora')
# async def calcular(a: int, b: int, c: int):
async def calcular( c: int, a: int = Query(default=None, gt=5),b: int = Query(default=None, gt=10), x_geek: str = Header(default=None)):
    resultado = a + b + c
    print(x_geek)
    return {"resultado": resultado}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
