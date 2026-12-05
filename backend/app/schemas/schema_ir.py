from typing import Literal
from pydantic import BaseModel, Field

CanonicalType = Literal[
    "uuid",
    "varchar",
    "text",
    "integer",
    "bigint",
    "decimal",
    "boolean",
    "timestamp",
    "json",
]


class ForeignKeyRef(BaseModel):
    table: str
    column: str = "id"


class ColumnDef(BaseModel):
    name: str
    data_type: CanonicalType
    length: int | None = None
    nullable: bool = True
    primary_key: bool = False
    unique: bool = False
    default: str | None = None
    references: ForeignKeyRef | None = None


class TableDef(BaseModel):
    name: str
    description: str = ""
    columns: list[ColumnDef] = Field(default_factory=list)


class SchemaIR(BaseModel):
    tables: list[TableDef] = Field(default_factory=list)
