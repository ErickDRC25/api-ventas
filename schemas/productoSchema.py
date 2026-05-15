from pydantic import BaseModel
from typing import List

class Producto(BaseModel):
    id:int
    nombre:str
    precio:float
    stock:int
    categoria_id:int
    
class ProductoCreate(BaseModel):
    nombre:str
    precio:float
    stock:int
    categoria_id:int
    
    
