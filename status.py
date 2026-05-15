from fastapi import HTTPException


def campo_obligatorio(campo:str):
    raise HTTPException(status_code=400,detail= f" {campo} es obligatorio")

def ya_existe(campo:str):
    raise HTTPException(status_code=409,detail=f" {campo} ya existe")

def no_existe(campo:str):
    raise HTTPException(status_code=404,detail=f" {campo} inexistente")

def credenciales_incorrectas():
    raise HTTPException(status_code=401,detail="Crendeciales incorrectas")

def no_permisos():
    raise HTTPException(status_code=403,detail="No tienen permisos de admin")

def no_procesable(mssg:str):
    raise HTTPException(status_code=422,detail=f"{mssg}")

def retorno_mssg(tabla:str, accion:str):
    return {"message":f"{tabla} {accion} correctamente"}

