from pydantic import BaseModel

class Categoria(BaseModel):
    id:int
    nombre:str

class CategoriaCreate(BaseModel):
    nombre:str