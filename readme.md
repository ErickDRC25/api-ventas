# API Ventas - FastAPI

Sistema backend de ventas desarrollado con FastAPI y SQLAlchemy. Permite gestionar usuarios, autenticación JWT, productos, categorías y ventas con control de stock y protección de rutas mediante roles.

# Tecnologías
- FastAPI
- SQLAlchemy
- JWT
- MySQL
- Pydantic

# Funcionalidades
- Login JWT
- Roles admin/user
- CRUD productos
- CRUD categorías
- Registro de ventas
- Detalle de ventas
- Historial de compras
- Resumen de compras
- Control de stock
- Paginación
- Validaciones
- Protección de rutas

# Instalación

```bash
git clone URL_REPOSITORIO
cd api_ventas
pip install -r requirements.txt
```

# Variables de entorno

Crear archivo `.env`:

```env
SECRET_KEY=tu_clave
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRED=30
```

# Ejecutar proyecto

```bash
uvicorn app:app --reload
```

# Swagger

```text
http://127.0.0.1:8000/docs
```

# Autor

Erick Diego Romero Cruz.
