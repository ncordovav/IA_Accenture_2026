from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta del usuario, entre 3 y 500 caracteres.",
        examples=["Cual es el plazo para devolver un producto?"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(description="Texto de la respuesta.")
    fuentes: list[str] = Field(
        description="Documentos que la respaldan; vacia si no hay."
    )


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Que regla incumple.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Codigo estable del error.")
    mensaje: str = Field(description="Explicacion legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, si aplica."
    )
