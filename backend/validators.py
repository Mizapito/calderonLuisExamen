import re
from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

ESTADOS_VALIDOS = ("programado", "en_vuelo", "aterrizado", "cancelado")

class VueloBase(BaseModel):
    numero_vuelo: str = Field(..., min_length=6, max_length=6)
    aerolinea: str = Field(..., min_length=1, max_length=60)
    origen: str = Field(..., min_length=3, max_length=3)
    destino: str = Field(..., min_length=3, max_length=3)
    fecha_salida: datetime
    fecha_llegada: datetime
    estado: Literal["programado", "en_vuelo", "aterrizado", "cancelado"] = "programado"
    capacidad: int = Field(..., gt=0)
    precio_base: float = Field(..., ge=0)

    @field_validator("numero_vuelo")
    @classmethod
    def validar_numero_vuelo(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.match(r"^[A-Z]{2}\d{4}$", v):
            raise ValueError("numero_vuelo debe tener formato AA1234 (2 letras y 4 dígitos).")
        return v

    @field_validator("aerolinea")
    @classmethod
    def validar_aerolinea(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("aerolinea es obligatoria.")
        return v

    @field_validator("origen", "destino")
    @classmethod
    def validar_iata(cls, v: str) -> str:
        v = v.strip().upper()
        if not re.match(r"^[A-Z]{3}$", v):
            raise ValueError("El código IATA debe tener exactamente 3 letras.")
        return v

    @model_validator(mode="after")
    def validar_reglas_negocio(self):
        if self.origen == self.destino:
            raise ValueError("El destino debe ser distinto del origen.")
        if self.fecha_llegada <= self.fecha_salida:
            raise ValueError("fecha_llegada debe ser posterior a fecha_salida.")
        return self

class VueloCreate(VueloBase):
    pass

class VueloUpdate(VueloBase):
    pass