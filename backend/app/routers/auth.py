from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Usuario
from ..schemas import UsuarioCreate, UsuarioResponse, Token
from ..auth import verify_password, get_password_hash, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])

@router.post("/register", response_model=UsuarioResponse)
def registrar_usuario(user_in: UsuarioCreate, db: Session = Depends(get_db)):
    existente = db.query(Usuario).filter((Usuario.nombre_usuario == user_in.nombre_usuario) | (Usuario.correo == user_in.correo)).first()
    if existente:
        raise HTTPException(status_code=400, detail="El nombre de usuario o correo ya está registrado")
    usuario = Usuario(
        nombre_usuario=user_in.nombre_usuario,
        nombre_completo=user_in.nombre_completo,
        correo=user_in.correo,
        contrasena_hash=get_password_hash(user_in.contrasena),
        rol=user_in.rol
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.nombre_usuario == form_data.username).first()
    if not usuario or not verify_password(form_data.password, usuario.contrasena_hash):
        raise HTTPException(status_code=400, detail="Usuario o contraseña incorrectos")
    if not usuario.activo:
        raise HTTPException(status_code=400, detail="Usuario inactivo")
    token_acceso = create_access_token(data={"sub": usuario.nombre_usuario, "role": usuario.rol})
    return {
        "access_token": token_acceso,
        "token_type": "bearer",
        "usuario": usuario
    }

@router.get("/me", response_model=UsuarioResponse)
def mi_perfil(usuario_actual: Usuario = Depends(get_current_user)):
    return usuario_actual
