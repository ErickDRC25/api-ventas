from config.db import engine,ProductosTable,CategoriasTable
from schemas.productoSchema import ProductoCreate,Producto
from fastapi import APIRouter,Depends
from utils.security import obtener_usuario_actual
from status import campo_obligatorio,no_existe,retorno_mssg,ya_existe,no_permisos,no_procesable
from services.services import obtener,insertar,listar,actualizar,eliminar,obtener_campo

productosrouter=APIRouter()

@productosrouter.post("/crear/producto",tags=["Producto"])
def crear_producto(data:ProductoCreate,user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario != "admin":
     no_permisos()

     if not data.nombre or data.nombre.strip() == "":
          campo_obligatorio("nombre")

     if data.precio is None:
          campo_obligatorio("precio")
     elif data.precio <=0:
          no_procesable("Error precio invalido")
          
     if data.stock is None:
          campo_obligatorio("stock")
     elif data.stock < 0:
          no_procesable("Error stock invalido")

     if data.categoria_id is None:
          campo_obligatorio("categoria_id")
     
    with engine.begin() as conn:
     categoria=obtener(conn,CategoriasTable,CategoriasTable.c.id,data.categoria_id)
     if categoria is None:
          no_existe("categoria")
     
     producto=obtener(conn,ProductosTable,ProductosTable.c.nombre,data.nombre)
     
     if producto is not None:
          ya_existe(f"El producto {producto.nombre}")
     
     producto_nuevo={
          "nombre":data.nombre.capitalize(),
          "precio":data.precio,
          "stock":data.stock,
          "categoria_id":data.categoria_id
     }
     
     insertar(conn,ProductosTable,producto_nuevo)
     return retorno_mssg("producto","creado")


@productosrouter.get("/listar/productos",tags=["Producto"])
def listar_productos():
     with engine.connect() as conn:
          resultado=listar(conn,ProductosTable)
          return [row._asdict() for row in resultado]
    
    
    
@productosrouter.put("/actualizar/productos/{idProducto}",tags=["Producto"])
def actualizar_productos(idProducto:int,data:ProductoCreate,user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario!="admin":
         no_permisos()
    
    if not data.nombre or data.nombre.strip()=="":
         campo_obligatorio("nombre")
         
    if  data.precio is None:
         campo_obligatorio("precio")
    elif data.precio<=0:
         no_procesable("Error precio invalido")
         
    if  data.stock is None:
         campo_obligatorio("stock")
    elif data.stock<0:
         no_procesable("Error stock invalido")
         
    if  data.categoria_id is None:
         campo_obligatorio("categoria_id")
    
    with engine.begin() as conn:
     categoria=obtener(conn,CategoriasTable,CategoriasTable.c.id,data.categoria_id)
     if categoria is None:
          no_existe("categoria")
     
     
     
     producto_existente =obtener_campo(conn,ProductosTable,ProductosTable.c.nombre,data.nombre,ProductosTable.c.id,idProducto)
     if producto_existente is not None:
          ya_existe(f"El producto {data.nombre}")
     
     producto_actualizado={
          "nombre":data.nombre.capitalize(),
          "precio":data.precio,
          "stock":data.stock,
          "categoria_id":data.categoria_id
     }
     
     actualizar(conn,ProductosTable,ProductosTable.c.id,idProducto,producto_actualizado)
     return retorno_mssg("Producto","actualizado")
     
    
    
@productosrouter.delete("/eliminar/producto/{idProducto}",tags=["Producto"])
def eliminar_producto(idProducto:int , user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario != "admin":
         no_permisos()
         
    with engine.begin() as conn:
     eliminar(conn,ProductosTable,ProductosTable.c.id,idProducto)
     return retorno_mssg("Producto","eliminado")
    
    
@productosrouter.get("/productos/bajo-stock",tags=["Producto"])
def producto_bajo_stock(user=Depends(obtener_usuario_actual)):
     rolusuario=user['rol']
     if rolusuario != "admin":
          no_permisos()
     with engine.connect() as conn:
          resultado=conn.execute(ProductosTable.select().where(ProductosTable.c.stock < 5)).fetchall()
          return [ row._asdict() for row in resultado]
          
          

@productosrouter.get("/paginacion/productos",tags=["Producto"])
def listar_productos_paginacion(limit:int = 5, offset: int = 0):
     with engine.connect() as conn:
          query=ProductosTable.select().limit(limit).offset(offset)
          
          resultado=conn.execute(query).fetchall()
          return [ row._asdict() for row in resultado]