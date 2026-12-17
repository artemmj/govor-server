from pydantic import BaseModel


class PaginationMetaSchema(BaseModel):
    total: int
    limit: int
    offset: int
    has_next: bool


class ApiResponseSchema[T](BaseModel):
    data: T
    meta: PaginationMetaSchema
