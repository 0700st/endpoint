from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional
import re

app = FastAPI(title="User Registration API", version="1.0.0")

class Rol(str, Enum):
    USUARIO = "usuario"
    ADMIN = "admin"

# Simulated in-memory database
users_db: dict[str, dict] = {}


class UserCreate(BaseModel):
    """Modelo para la creación de un nuevo usuario."""
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    rol: Rol = Rol.USUARIO

    @field_validator("password")
    @classmethod
    def validate_password_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v


class UserResponse(BaseModel):
    """Modelo para la respuesta exitosa de registro."""
    message: str
    user: dict

@app.post("/users", status_code=201, summary="Registrar un nuevo usuario")
def create_user(user: UserCreate):
    """
    Registra un nuevo usuario en el sistema.
    
    - **email**: Dirección de correo electrónico válida.
    - **password**: Contraseña con al menos 8 caracteres.
    - **rol**: Rol del usuario ('usuario' por defecto, o 'admin').
    
    Retorna un mensaje de éxito con los datos del usuario registrado.
    Lanza un error 409 si el usuario ya existe.
    """
    # Verificar si el usuario ya existe
    if user.email in users_db:
        raise HTTPException(
            status_code=409,
            detail=f"El usuario con el email '{user.email}' ya existe."
        )

    # Guardar el usuario en la base de datos simulada
    users_db[user.email] = {
        "email": user.email,
        "password": user.password,  # En producción, usar hash (bcrypt, etc.)
        "full_name": user.full_name,
        "rol": user.rol
    }

    return UserResponse(
        message="Usuario registrado exitosamente",
        user={
            "email": user.email,
            "full_name": user.full_name,
            "rol": user.rol
        }
    )


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
#
# 1. INSTALACIÓN DE DEPENDENCIAS:
#    pip install fastapi uvicorn pydantic[email]
#
# 2. EJECUTAR EL SERVIDOR CON UVICORN:
#    uvicorn main:app --reload --host 0.0.0.0 --port 8000
#
#    - `main` es el nombre del archivo Python (ajústalo si tu archivo tiene otro nombre)
#    - `--reload` habilita recarga automática al guardar cambios (solo para desarrollo)
#    - `--host 0.0.0.0` permite acceso desde otras máquinas en la red
#    - `--port 8000` especifica el puerto (cámbialo si está en uso)
#
# 3. DOCUMENTACIÓN INTERACTIVA (Swagger UI):
#    Una vez iniciado el servidor, abre en tu navegador:
#    http://localhost:8000/docs
#
#    También puedes acceder a la documentación ReDoc en:
#    http://localhost:8000/redoc
#
# 4. PROBAR EL ENDPOINT CON CURL:
#
#    Ejemplo de registro exitoso:
#    curl -X POST http://localhost:8000/users \
#         -H "Content-Type: application/json" \
#         -d '{
#             "email": "juan.perez@example.com",
#             "password": "miContraseña123",
#             "full_name": "Juan Pérez"
#         }'
#
#    Respuesta esperada (201 Created):
#    {
#        "message": "Usuario registrado exitosamente",
#        "user": {
#            "email": "juan.perez@example.com",
#            "full_name": "Juan Pérez"
#        }
#    }
#
#    Ejemplo de error - usuario ya existe (409 Conflict):
#    curl -X POST http://localhost:8000/users \
#         -H "Content-Type: application/json" \
#         -d '{
#             "email": "juan.perez@example.com",
#             "password": "otraContraseña456"
#         }'
#
#    Respuesta esperada (409 Conflict):
#    {
#        "detail": "El usuario con el email 'juan.perez@example.com' ya existe"
#    }
#
#    Ejemplo de error - contraseña demasiado corta (422 Unprocessable Entity):
#    curl -X POST http://localhost:8000/users \
#         -H "Content-Type: application/json" \
#         -d '{
#             "email": "maria.gomez@example.com",
#             "password": "123"
#         }'
#
#    Respuesta esperada (422 Unprocessable Entity):
#    {
#        "detail": [
#            {
#                "loc": ["body", "password"],
#                "msg": "La contraseña debe tener al menos 8 caracteres",
#                "type": "value_error"
#            }
#        ]
#    }
#
#    Ejemplo de error - email inválido (422 Unprocessable Entity):
#    curl -X POST http://localhost:8000/users \
#         -H "Content-Type: application/json" \
#         -d '{
#             "email": "email-invalido",
#             "password": "contraseñaValida1"
#         }'
#
#    Respuesta esperada (422 Unprocessable Entity):
#    {
#        "detail": [
#            {
#                "loc": ["body", "email"],
#                "msg": "value is not a valid email address",
#                "type": "value_error"
#            }
#        ]
#    }
#
# 5. PROBAR DESDE EL NAVEGADOR:
#    - Ve a http://localhost:8000/docs
#    - Busca el endpoint POST /users
#    - Haz clic en "Try it out"
#    - Ingresa los datos en el campo "Body"
#    - Haz clic en "Execute"
#    - Revisa la respuesta en la sección "Response Body"
#
# =============================================================================