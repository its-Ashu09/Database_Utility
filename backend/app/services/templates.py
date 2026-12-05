from app.schemas.schema_ir import ColumnDef, ForeignKeyRef, SchemaIR, TableDef

TEMPLATES: dict[str, dict] = {
    "basic_storefront": {
        "id": "basic_storefront",
        "name": "Basic E-Commerce Storefront",
        "description": "Customers, products, orders, and order items for a standard online store.",
        "schema": SchemaIR(
            tables=[
                TableDef(
                    name="customers",
                    description="Registered store customers",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="email", data_type="varchar", length=255, unique=True, nullable=False),
                        ColumnDef(name="full_name", data_type="varchar", length=120, nullable=False),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="products",
                    description="Catalog of products available for sale",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="sku", data_type="varchar", length=64, unique=True, nullable=False),
                        ColumnDef(name="name", data_type="varchar", length=200, nullable=False),
                        ColumnDef(name="price", data_type="decimal", nullable=False),
                        ColumnDef(name="stock_qty", data_type="integer", nullable=False, default="0"),
                        ColumnDef(name="is_active", data_type="boolean", nullable=False, default="TRUE"),
                    ],
                ),
                TableDef(
                    name="orders",
                    description="Customer purchase orders",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(
                            name="customer_id",
                            data_type="uuid",
                            nullable=False,
                            references=ForeignKeyRef(table="customers", column="id"),
                        ),
                        ColumnDef(name="status", data_type="varchar", length=40, nullable=False, default="'pending'"),
                        ColumnDef(name="total_amount", data_type="decimal", nullable=False),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="order_items",
                    description="Line items inside each order",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(
                            name="order_id",
                            data_type="uuid",
                            nullable=False,
                            references=ForeignKeyRef(table="orders", column="id"),
                        ),
                        ColumnDef(
                            name="product_id",
                            data_type="uuid",
                            nullable=False,
                            references=ForeignKeyRef(table="products", column="id"),
                        ),
                        ColumnDef(name="quantity", data_type="integer", nullable=False),
                        ColumnDef(name="unit_price", data_type="decimal", nullable=False),
                    ],
                ),
            ]
        ),
    },
    "marketplace": {
        "id": "marketplace",
        "name": "Multi-Vendor Marketplace",
        "description": "Vendors, storefronts, products, orders, and payouts.",
        "schema": SchemaIR(
            tables=[
                TableDef(
                    name="vendors",
                    description="Third-party sellers on the marketplace",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="store_name", data_type="varchar", length=150, unique=True, nullable=False),
                        ColumnDef(name="contact_email", data_type="varchar", length=255, nullable=False),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="products",
                    description="Products listed by vendors",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(
                            name="vendor_id",
                            data_type="uuid",
                            nullable=False,
                            references=ForeignKeyRef(table="vendors", column="id"),
                        ),
                        ColumnDef(name="title", data_type="varchar", length=200, nullable=False),
                        ColumnDef(name="price", data_type="decimal", nullable=False),
                        ColumnDef(name="stock_qty", data_type="integer", nullable=False, default="0"),
                    ],
                ),
            ]
        ),
    },
    "full_ecommerce": {
        "id": "full_ecommerce",
        "name": "Full Production E-Commerce",
        "description": "Complete 12-table e-commerce schema: customers, addresses, categories, products, carts, orders, payments, shipments, reviews, and coupons.",
        "schema": SchemaIR(
            tables=[
                TableDef(
                    name="customers",
                    description="Registered store customers",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="email", data_type="varchar", length=255, unique=True, nullable=False),
                        ColumnDef(name="full_name", data_type="varchar", length=120, nullable=False),
                        ColumnDef(name="phone", data_type="varchar", length=30, nullable=True),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="addresses",
                    description="Customer shipping and billing addresses",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="customer_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="customers", column="id")),
                        ColumnDef(name="label", data_type="varchar", length=50, nullable=False, default="'home'"),
                        ColumnDef(name="street", data_type="varchar", length=255, nullable=False),
                        ColumnDef(name="city", data_type="varchar", length=100, nullable=False),
                        ColumnDef(name="postal_code", data_type="varchar", length=20, nullable=False),
                        ColumnDef(name="country", data_type="varchar", length=80, nullable=False),
                    ],
                ),
                TableDef(
                    name="categories",
                    description="Product categories",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="name", data_type="varchar", length=120, unique=True, nullable=False),
                        ColumnDef(name="slug", data_type="varchar", length=120, unique=True, nullable=False),
                    ],
                ),
                TableDef(
                    name="products",
                    description="Catalog of products",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="category_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="categories", column="id")),
                        ColumnDef(name="sku", data_type="varchar", length=64, unique=True, nullable=False),
                        ColumnDef(name="name", data_type="varchar", length=200, nullable=False),
                        ColumnDef(name="price", data_type="decimal", nullable=False),
                        ColumnDef(name="stock_qty", data_type="integer", nullable=False, default="0"),
                        ColumnDef(name="is_active", data_type="boolean", nullable=False, default="TRUE"),
                    ],
                ),
                TableDef(
                    name="carts",
                    description="Active shopping carts",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="customer_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="customers", column="id")),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="cart_items",
                    description="Items inside a shopping cart",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="cart_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="carts", column="id")),
                        ColumnDef(name="product_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="products", column="id")),
                        ColumnDef(name="quantity", data_type="integer", nullable=False, default="1"),
                    ],
                ),
                TableDef(
                    name="coupons",
                    description="Promotional discount codes",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="code", data_type="varchar", length=40, unique=True, nullable=False),
                        ColumnDef(name="discount_percent", data_type="integer", nullable=False),
                        ColumnDef(name="expires_at", data_type="timestamp", nullable=True),
                    ],
                ),
                TableDef(
                    name="orders",
                    description="Customer purchase orders",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="customer_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="customers", column="id")),
                        ColumnDef(name="address_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="addresses", column="id")),
                        ColumnDef(name="coupon_id", data_type="uuid", nullable=True, references=ForeignKeyRef(table="coupons", column="id")),
                        ColumnDef(name="status", data_type="varchar", length=40, nullable=False, default="'pending'"),
                        ColumnDef(name="total_amount", data_type="decimal", nullable=False),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
                TableDef(
                    name="order_items",
                    description="Line items inside an order",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="order_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="orders", column="id")),
                        ColumnDef(name="product_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="products", column="id")),
                        ColumnDef(name="quantity", data_type="integer", nullable=False),
                        ColumnDef(name="unit_price", data_type="decimal", nullable=False),
                    ],
                ),
                TableDef(
                    name="payments",
                    description="Payment transactions for orders",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="order_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="orders", column="id")),
                        ColumnDef(name="provider", data_type="varchar", length=50, nullable=False),
                        ColumnDef(name="status", data_type="varchar", length=40, nullable=False, default="'pending'"),
                        ColumnDef(name="amount", data_type="decimal", nullable=False),
                        ColumnDef(name="paid_at", data_type="timestamp", nullable=True),
                    ],
                ),
                TableDef(
                    name="shipments",
                    description="Shipping and tracking details",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="order_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="orders", column="id")),
                        ColumnDef(name="carrier", data_type="varchar", length=80, nullable=False),
                        ColumnDef(name="tracking_number", data_type="varchar", length=120, nullable=True),
                        ColumnDef(name="status", data_type="varchar", length=40, nullable=False, default="'preparing'"),
                    ],
                ),
                TableDef(
                    name="reviews",
                    description="Customer product reviews and ratings",
                    columns=[
                        ColumnDef(name="id", data_type="uuid", primary_key=True, nullable=False),
                        ColumnDef(name="product_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="products", column="id")),
                        ColumnDef(name="customer_id", data_type="uuid", nullable=False, references=ForeignKeyRef(table="customers", column="id")),
                        ColumnDef(name="rating", data_type="integer", nullable=False),
                        ColumnDef(name="comment", data_type="text", nullable=True),
                        ColumnDef(name="created_at", data_type="timestamp", default="CURRENT_TIMESTAMP"),
                    ],
                ),
            ]
        ),
    },
}


def list_templates() -> list[dict]:
    return [
        {
            "id": t["id"],
            "name": t["name"],
            "description": t["description"],
            "table_count": len(t["schema"].tables),
        }
        for t in TEMPLATES.values()
    ]


def get_template_schema(template_id: str) -> SchemaIR | None:
    tpl = TEMPLATES.get(template_id)
    return tpl["schema"] if tpl else None
