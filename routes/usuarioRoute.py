from fastapi import APIRouter,HTTPException
from config.db import engine,UsuarioTable
from schemas.usuarioSchema import UsuarioCreate

from status import campo_obligatorio,ya_existe
from services.services import emailExistente,hash_password,insertar

usuariorouter=APIRouter()

@usuariorouter.post("/crear/usuario",tags=["Usuario"])
def crear_usuario(data:UsuarioCreate):
    if not data.nombre or data.nombre.strip()=="":
         campo_obligatorio("nombre")
    if not data.email or data.email.strip()=="":
         campo_obligatorio("email")
    if not data.password or data.password.strip()=="":
        campo_obligatorio("password")
    
    with engine.begin() as conn:
        usuario=emailExistente(conn,data.email)
        if usuario is not None:
            raise ya_existe("email")   
        
        usuario_nuevo={
                "nombre":data.nombre,
                "email":data.email,
                "password":hash_password(data.password),
                "rol":"usuario"
            }
            
        insertar(conn,UsuarioTable,usuario_nuevo)
        return {"message":"Se inserto correctamente los datos "}
        