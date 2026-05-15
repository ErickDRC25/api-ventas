from fastapi import FastAPI
from routes.usuarioRoute import usuariorouter
from routes.loginRoute import loginrouter
from routes.categoriaRoute import categoriarouter
from routes.productosRoute import productosrouter
from routes.ventaRoute import ventarouter

app=FastAPI()

app.include_router(usuariorouter)
app.include_router(loginrouter)
app.include_router(categoriarouter)
app.include_router(productosrouter)
app.include_router(ventarouter)