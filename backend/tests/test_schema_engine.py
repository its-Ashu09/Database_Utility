from app.schemas.schema_ir import ColumnDef, ForeignKeyRef, SchemaIR, TableDef
from app.services.diff_compiler import compile_schema_diff
from app.services.sql_compiler import compile_schema_to_sql
from app.services.templates import get_template_schema, list_templates
from app.services.validator import validate_schema


def test_all_templates_are_valid():
    templates = list_templates()
    assert len(templates) >= 3
    for tpl in templates:
        schema = get_template_schema(tpl["id"])
        assert schema is not None
        result = validate_schema(schema)
        assert result.valid, f"Template {tpl['id']} failed validation: {result.errors}"


def test_validator_catches_broken_foreign_key():
    schema = SchemaIR(
        tables=[
            TableDef(
                name="orders",
                columns=[
                    ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                    ColumnDef(
                        name="customer_id",
                        data_type="uuid",
                        nullable=False,
                        references=ForeignKeyRef(table="customers", column="id"),
                    ),
                ],
            )
        ]
    )
    result = validate_schema(schema)
    assert not result.valid
    assert any("missing table 'customers'" in err for err in result.errors)


def test_sql_compiler_postgresql_and_mysql():
    schema = SchemaIR(
        tables=[
            TableDef(
                name="users",
                columns=[
                    ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                    ColumnDef(name="email", data_type="varchar", length=255, unique=True, nullable=False),
                    ColumnDef(name="is_active", data_type="boolean", nullable=False, default="TRUE"),
                ],
            )
        ]
    )
    pg_sql = compile_schema_to_sql(schema, target_db="postgresql")
    mysql_sql = compile_schema_to_sql(schema, target_db="mysql")

    assert "UUID PRIMARY KEY" in pg_sql
    assert "CHAR(36) PRIMARY KEY" in mysql_sql
    assert "TINYINT(1)" in mysql_sql


def test_diff_compiler_generates_alter_statements():
    v1 = SchemaIR(
        tables=[
            TableDef(
                name="products",
                columns=[
                    ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                    ColumnDef(name="name", data_type="varchar", length=200, nullable=False),
                ],
            )
        ]
    )
    v2 = SchemaIR(
        tables=[
            TableDef(
                name="products",
                columns=[
                    ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                    ColumnDef(name="name", data_type="varchar", length=200, nullable=False),
                    ColumnDef(name="price", data_type="decimal", nullable=False),
                ],
            )
        ]
    )
    diff_sql = compile_schema_diff(v1, v2, target_db="postgresql")
    assert "ALTER TABLE products ADD COLUMN price NUMERIC(12, 2) NOT NULL;" in diff_sql
