from pydantic import BaseModel
from typing import List




class ProductoVenta(BaseModel):
    producto_id:int
    cantidad:int    
    

class VentaCreate(BaseModel):
    productos: List[ProductoVenta]