from config.db import engine,UsuarioTable
from status import ya_existe,no_existe
from passlib.context import CryptContext

pwd=CryptContext(schemes=["bcrypt"],deprecated="auto")

def hash_password(password:str):
    return pwd.hash(password)

def verify_password(password_plain , password_hash):
    return pwd.verify(password_plain,password_hash)

def emailExistente(conn,email:str):
    
        usuario_email= conn.execute(UsuarioTable.select().where(UsuarioTable.c.email==email)).first()
        
        
        return usuario_email
    
def insertar(conn,tabla:str,data:dict):
        resultado=conn.execute(tabla.insert().values(data))
        return resultado
        
        

def obtener(conn,tabla:str,tabla_columna:str,campo):
        resultado= conn.execute(tabla.select().where(tabla_columna==campo)).first()
        return resultado
    
def obtener_campo(conn,tabla:str,tabla_columna_nombre:str,campo_nombre:str,tabla_columna_id:int,campo_id:int):
        resultado= conn.execute(tabla.select().where((tabla_columna_nombre==campo_nombre)&(tabla_columna_id!=campo_id))).first()
        return resultado

def listar(conn,tabla:str):
    with engine.connect() as conn:
        resultado=conn.execute(tabla.select()).fetchall()
        return resultado
    
def actualizar(conn,tabla:str,tabla_columna:str,campo,data:dict):
        conn.execute(tabla.update().where(tabla_columna==campo).values(data))
        
        
def eliminar(conn,tabla:str,tabla_columna:str,campo):
        conn.execute(tabla.delete().where(tabla_columna==campo))
        

