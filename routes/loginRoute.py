from fastapi import APIRouter,HTTPException
from schemas.loginSchema import Login
from config.db import engine,UsuarioTable
from services.services import obtener,verify_password
from status import credenciales_incorrectas
from utils.jwt import crear_token


loginrouter=APIRouter()

@loginrouter.post("/auth/login",tags=["Login"])
def login(data:Login):
        with engine.connect() as conn:
            usuario= obtener(conn,UsuarioTable,UsuarioTable.c.email,data.email)
            if usuario is None:
                credenciales_incorrectas()
            
            usuario_dict=usuario._asdict()
            
            if not verify_password(data.password,usuario_dict['password']):
                credenciales_incorrectas()
            
            token = crear_token({
                "id":int(usuario_dict['id']),
                "rol":usuario_dict['rol']
            })
            
            return{
                "access_token":token,
                "token_type":"bearer"
            }