"""Esquemas Pydantic de entrada y salida para la API."""

import re
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta del usuario, entre 3 y 500 caracteres.",
        examples=["¿Cuál es la dirección del Registro Civil de Ñuñoa?"],
    )

    @field_validator("pregunta")
    @classmethod
    def validar_contenido_util(cls, valor: str) -> str:
        if not re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", valor):
            raise ValueError("La pregunta debe contener al menos una letra.")
        return valor


class Respuesta(BaseModel):
    trace_id: str
    respuesta: str = Field(description="Texto de la respuesta.")
    fuentes: list[str] = Field(
        description="Documentos que la respaldan; vacía si no hay."
    )
    revision_humana_requerida: bool
    auditoria: list[dict[str, Any]]


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Qué regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable del error.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
