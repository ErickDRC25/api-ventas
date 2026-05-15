from config.db import engine,UsuarioTable,VentasTable,DetalleVentasTable,ProductosTable
from schemas.ventasSchema import VentaCreate
from fastapi import APIRouter,Depends
from utils.security import obtener_usuario_actual
from services.services import obtener,insertar,actualizar
from status import no_existe,no_procesable,retorno_mssg,no_permisos
from datetime import datetime
from sqlalchemy import select,func

ventarouter=APIRouter()

@ventarouter.post("/crear/venta",tags=["Venta"])
def crear_venta(data:VentaCreate,user=Depends(obtener_usuario_actual)):
    idusuario=int(user['id'])
    
    with engine.begin() as conn:
        total=0
        for item in data.productos: 
            productoid= item.producto_id
            cantidad=item.cantidad
            
            producto_existente=obtener(conn,ProductosTable,ProductosTable.c.id,productoid)
            if producto_existente is None:
                no_existe("Producto")
            
            if cantidad > producto_existente.stock:
                no_procesable(f"La cantidad: {cantidad} - sobrepasa el stock: {producto_existente.stock}")
            
            subtotal=producto_existente.precio * cantidad
            total +=subtotal
        
        venta_nueva={
            "usuario_id":idusuario,
            "total":total,
            "fecha":datetime.utcnow()
        }
        
        resultado=insertar(conn,VentasTable,venta_nueva)
        id_venta=resultado.lastrowid
        
        for item in data.productos:
            productoDetalleId=item.producto_id
            cantidadDetalle=item.cantidad
            
            producto=obtener(conn,ProductosTable,ProductosTable.c.id,productoDetalleId)
            subtotalDetalle= cantidadDetalle * producto.precio
            
            detalleVenta_nuevo={
                "venta_id":id_venta,
                "producto_id":productoDetalleId,
                "cantidad":cantidadDetalle,
                "subtotal":subtotalDetalle
            }
            
            stock_actualizado= producto.stock - cantidadDetalle
            insertar(conn,DetalleVentasTable,detalleVenta_nuevo)
            
            stock_nuevo={
                "stock":stock_actualizado
            }
            actualizar(conn,ProductosTable,ProductosTable.c.id,productoDetalleId,stock_nuevo)
        return retorno_mssg("Venta","agregada")
    

        
    
@ventarouter.get("/listar/ventas",tags=["Venta"])
def listar_ventas(user=Depends(obtener_usuario_actual)):
    rolusuario= user['rol']
    if rolusuario != "admin":
        no_permisos()
        
    with engine.connect() as conn:
        tablaunida= VentasTable.join(UsuarioTable,VentasTable.c.usuario_id==UsuarioTable.c.id)
        query= select(
            VentasTable.c.id.label("id_venta"),
            UsuarioTable.c.nombre.label("usuario"),
            VentasTable.c.total,
            VentasTable.c.fecha
        ).select_from(tablaunida)
        
        resultado=conn.execute(query).fetchall()
        
        return [ row._asdict() for row in resultado]
    
    
@ventarouter.get("/obtener/venta/{idVenta}",tags=["Venta"])
def obtener_detalle_venta(idVenta:int, user=Depends(obtener_usuario_actual)):
    usuariorol=user['rol']

    if usuariorol != "admin":
        no_permisos()
        
    with engine.connect() as conn:
        tablaUnida=VentasTable.join(
            UsuarioTable,VentasTable.c.usuario_id==UsuarioTable.c.id
        ).join(
            DetalleVentasTable,VentasTable.c.id==DetalleVentasTable.c.venta_id
        ).join(
            ProductosTable,DetalleVentasTable.c.producto_id==ProductosTable.c.id
        )
        
        query=select(
            VentasTable.c.id.label("id_venta"),
            UsuarioTable.c.nombre.label("usuario"),
            VentasTable.c.total,
            ProductosTable.c.nombre.label("producto"),
            DetalleVentasTable.c.cantidad,
            DetalleVentasTable.c.subtotal,
            VentasTable.c.fecha
        ).select_from(tablaUnida).where(VentasTable.c.id==idVenta)
        
        resultado=conn.execute(query).fetchall()
        if not resultado:
            no_existe("Venta")
        datosGenerales= resultado[0]
        
        detalle_venta={
            "id_venta":datosGenerales.id_venta,
            "usuario":datosGenerales.usuario,
            "total":datosGenerales.total,
            "productos":[],
            "fecha":datosGenerales.fecha
        }
        
        for row in resultado:
            producto={
                "producto":row.producto,
                "cantidad":row.cantidad,
                "subtotal":row.subtotal
            }
            detalle_venta['productos'].append(producto)
        
        return detalle_venta
            
    
@ventarouter.get("/mis-compras",tags=["Compras"])
def mis_compras(user=Depends(obtener_usuario_actual)):
    idusuario=int(user['id'])
    with engine.connect() as conn:
        unirtabla=VentasTable.join(
            UsuarioTable,UsuarioTable.c.id==VentasTable.c.usuario_id
        ).join(
            DetalleVentasTable,DetalleVentasTable.c.venta_id==VentasTable.c.id
        ).join(
            ProductosTable,ProductosTable.c.id==DetalleVentasTable.c.producto_id
        )
        
        query=select(
            VentasTable.c.id.label("codigo_compra"),
            VentasTable.c.total,
            ProductosTable.c.nombre.label("producto"),
            ProductosTable.c.precio.label("precio_unitario"),
            DetalleVentasTable.c.cantidad,
            VentasTable.c.fecha
        ).select_from(unirtabla).where(VentasTable.c.usuario_id==idusuario)
        
        resultado=conn.execute(query).fetchall()
        
        ventas={}
        for row in resultado:
            if row.codigo_compra not in ventas:
                ventas[row.codigo_compra]={
                    "codigo_compra":row.codigo_compra,
                    "total":row.total,
                    "productos":[],
                    "fecha":row.fecha
                }
            producto={
                "producto":row.producto,
                "precio_unitario":row.precio_unitario,
                "cantidad":row.cantidad
            }
            
            ventas[row.codigo_compra]["productos"].append(producto)
        
        return list(ventas.values())
                
       
@ventarouter.get("/mi_compra/{id_venta}",tags=["Compras"])
def mi_compra_porId(id_venta:int , user=Depends(obtener_usuario_actual)):
    idusuario=int(user['id'])
    with engine.connect() as conn:
        unirTabla=DetalleVentasTable.join(
            VentasTable,VentasTable.c.id==DetalleVentasTable.c.venta_id
        ).join(
            ProductosTable,DetalleVentasTable.c.producto_id==ProductosTable.c.id
        )
        query = select(
            VentasTable.c.id.label("codigo_compra"),
            ProductosTable.c.nombre.label("producto"),
            DetalleVentasTable.c.cantidad,
            DetalleVentasTable.c.subtotal,
            VentasTable.c.total,
            VentasTable.c.fecha
        ).select_from(unirTabla).where((VentasTable.c.id == id_venta) & (VentasTable.c.usuario_id == idusuario))
        
        resultado = conn.execute(query).fetchall()
        if not resultado:
            no_existe("Codigo venta")
        compras={}
        
        for row in resultado:
            if row.codigo_compra not in compras:
                compras[row.codigo_compra]={
                    "codigo_compra":row.codigo_compra,
                    "productos":[],
                    "total":row.total,
                    "fecha":row.fecha
                }
            producto={
                "producto":row.producto,
                "cantidad":row.cantidad,
                "subtotal":row.subtotal,
            }
            
            compras[row.codigo_compra]["productos"].append(producto)
            
        return list(compras.values())
        
        
@ventarouter.get("/mis-compras/resumen",tags=["Compras"])
def resumen_compras(user=Depends(obtener_usuario_actual)):
    idusuario=int(user['id'])
    with engine.connect() as conn:
        cantidad_compras=conn.execute(select(func.count()).select_from(VentasTable).where(VentasTable.c.usuario_id==idusuario)).scalar()
        suma=conn.execute(select(func.sum(VentasTable.c.total)).select_from(VentasTable).where(VentasTable.c.usuario_id==idusuario)).scalar()
        return {
            "total_compras":cantidad_compras,
            "dinero_gastado":suma
        }
       
        
