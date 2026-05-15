from config.db import engine,CategoriasTable,ProductosTable
from fastapi import APIRouter,Depends
from schemas.categoriaSchema import CategoriaCreate
from status import campo_obligatorio,no_existe,retorno_mssg,no_permisos,no_procesable
from services.services import insertar,listar,actualizar,obtener,eliminar
from utils.security import obtener_usuario_actual
from sqlalchemy import select

categoriarouter=APIRouter()

@categoriarouter.post("/crear/categoria",tags=["Categoria"])
def crear_categoria(data:CategoriaCreate,user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario!="admin":
         no_permisos()
    
    if not data.nombre or data.nombre=="":
        campo_obligatorio("nombre")
    with engine.begin() as conn:   
        categoria_nueva={
            "nombre":data.nombre.capitalize()
            }
            
        insertar(conn,CategoriasTable,categoria_nueva)
        return retorno_mssg("categoria","creada")
    
        
@categoriarouter.get("/listar/categoria",tags=["Categoria"])
def listar_categoria():
    with engine.connect() as conn:
        resultado=listar(conn,CategoriasTable)
        return [row._asdict() for row in resultado]

@categoriarouter.put("/actualizar/categoria",tags=["Categoria"])
def actualizar_categoria(idCategoria:int,data:CategoriaCreate,user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario!="admin":
         no_permisos()
    
    if not data.nombre or data.nombre=="":
        campo_obligatorio("nombre")
    
    with engine.begin() as conn:
        categoria=obtener(conn,CategoriasTable,CategoriasTable.c.id,idCategoria)
        if categoria is None:
            no_existe("categoria")
        
        categoria_actualizada={
            "nombre":data.nombre.capitalize()
        }
        
        actualizar(conn,CategoriasTable,CategoriasTable.c.id,idCategoria,categoria_actualizada)  
        return retorno_mssg("categoria","actualizada") 
    


@categoriarouter.delete("/eliminar/categoria",tags=["Categoria"])
def eliminar_categoria(idCategoria:int,user=Depends(obtener_usuario_actual)):
    rolusuario=user['rol']
    if rolusuario!="admin":
         no_permisos()
    
    with engine.begin() as conn:
        
        categoria=obtener(conn,CategoriasTable,CategoriasTable.c.id,idCategoria)
        if categoria is None:
            no_existe("categoria")
        
        productos_categoria=conn.execute(
            ProductosTable.select().where(ProductosTable.c.categoria_id==idCategoria)
        ).fetchall()
        
        if productos_categoria :
            no_procesable("La categoria tiene productos asocionado, no puede eliminar esta categoria")
            
        eliminar(conn,CategoriasTable,CategoriasTable.c.id,idCategoria)
        return retorno_mssg("categoria","eliminado")

@categoriarouter.get("/productos/categoria/{categoria}",tags=["Categoria"])
def listar_productos_categorias(categoria:str):
    with engine.connect() as conn:
        unirTabla=ProductosTable.join(CategoriasTable,CategoriasTable.c.id==ProductosTable.c.categoria_id)
        query=select(
            ProductosTable.c.id,
            ProductosTable.c.nombre.label("producto"),
            ProductosTable.c.precio,
            CategoriasTable.c.nombre.label("categoria")
        ).select_from(unirTabla).where(CategoriasTable.c.nombre==categoria.capitalize())
        
        resultado=conn.execute(query).fetchall()
        if not resultado:
            no_existe(f"La categoria: {categoria} es ")
        return [ row._asdict() for row in resultado]
    
    
    