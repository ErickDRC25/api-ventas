from sqlalchemy import create_engine,MetaData,Table

engine=create_engine("mysql+pymysql://root:mysqladmin@localhost:3306/db_gestion_inventario_ventas")
metadata=MetaData()

UsuarioTable=Table('usuarios',metadata,autoload_with=engine)
CategoriasTable=Table('categorias',metadata,autoload_with=engine)
ProductosTable=Table('productos',metadata,autoload_with=engine)
VentasTable=Table('ventas',metadata,autoload_with=engine)
DetalleVentasTable=Table('detalle_ventas',metadata,autoload_with=engine)