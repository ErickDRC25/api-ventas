from sqlalchemy import create_engine,MetaData,Table
from dotenv import load_dotenv
import os

load_dotenv()

DB_URL=os.getenv("DB_URL")
engine=create_engine(DB_URL)
metadata=MetaData()

UsuarioTable=Table('usuarios',metadata,autoload_with=engine)
CategoriasTable=Table('categorias',metadata,autoload_with=engine)
ProductosTable=Table('productos',metadata,autoload_with=engine)
VentasTable=Table('ventas',metadata,autoload_with=engine)
DetalleVentasTable=Table('detalle_ventas',metadata,autoload_with=engine)