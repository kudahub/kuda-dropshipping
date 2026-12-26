from decimal import Decimal
from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CategoryOut(ORMModel):
    id: int
    name: str
    slug: str
    parent_id: int | None = None


class SupplierCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    website_url: str | None = None
    contact_email: EmailStr | None = None
    provinces_served: str | None = None
    direct_fulfilment_confirmed: bool = False
    evidence_url: str | None = None
    evidence_notes: str | None = None


class SupplierOut(ORMModel):
    id: int
    name: str
    website_url: str | None
    direct_fulfilment_confirmed: bool
    evidence_url: str | None


class ProductCreate(BaseModel):
    category_id: int
    supplier_id: int | None = None
    name: str = Field(min_length=2, max_length=250)
    slug: str = Field(min_length=2, max_length=250)
    sku: str | None = None
    brand: str | None = None
    description: str | None = None
    supplier_cost: Decimal | None = Field(default=None, ge=0)
    retail_price: Decimal | None = Field(default=None, ge=0)


class ProductOut(ORMModel):
    id: int
    category_id: int
    supplier_id: int | None
    name: str
    slug: str
    sku: str | None
    brand: str | None
    status: str
    published: bool
    supplier_cost: Decimal | None
    retail_price: Decimal | None


class ProfitRequest(BaseModel):
    supplier_cost: Decimal = Field(gt=0)
    retail_price: Decimal = Field(gt=0)
    delivery_cost: Decimal = Field(ge=0, default=0)
    payment_fee_rate: Decimal = Field(ge=0, le=1, default=Decimal("0.029"))
    refund_allowance_rate: Decimal = Field(ge=0, le=1, default=Decimal("0.03"))
    monthly_fixed_cost: Decimal = Field(ge=0, default=0)


class ProfitResponse(BaseModel):
    gross_profit: Decimal
    gross_margin_pct: Decimal
    net_contribution: Decimal
    net_margin_pct: Decimal
    break_even_units: Decimal


class DeliveryRequest(BaseModel):
    province: str = Field(min_length=2, max_length=100)
    zone: str = Field(pattern="^(local|regional|national)$", default="national")
    weight_kg: Decimal = Field(gt=0)
    volumetric_kg: Decimal = Field(ge=0, default=Decimal("0"))
    base_fee: Decimal = Field(ge=0, default=Decimal("99"))
    per_kg_fee: Decimal = Field(ge=0, default=Decimal("12"))


class DeliveryResponse(BaseModel):
    province: str
    billable_weight_kg: Decimal
    delivery_cost: Decimal


class CashFlowRequest(BaseModel):
    opening_cash: Decimal = Field(ge=0)
    monthly_revenue: Decimal = Field(ge=0)
    monthly_cost_of_goods: Decimal = Field(ge=0)
    monthly_delivery_cost: Decimal = Field(ge=0)
    monthly_payment_fees: Decimal = Field(ge=0)
    monthly_fixed_cost: Decimal = Field(ge=0)
    monthly_refunds: Decimal = Field(ge=0)


class CashFlowResponse(BaseModel):
    net_cash_flow: Decimal
    closing_cash: Decimal
    break_even_revenue: Decimal


class InventoryUpdate(BaseModel):
    quantity: int = Field(ge=0)
    source: str = Field(min_length=2, max_length=30, default="manual")


class CustomerCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=200)
    phone: str | None = Field(default=None, max_length=50)
    marketing_consent: bool = False


class CustomerOut(ORMModel):
    id: int
    email: str
    full_name: str
    phone: str | None
    marketing_consent: bool


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=20)


class OrderCreate(BaseModel):
    customer: CustomerCreate
    items: list[OrderItemCreate] = Field(min_length=1)
    delivery_fee: Decimal = Field(ge=0)
    shipping_address: str = Field(min_length=5, max_length=500)
    shipping_province: str = Field(min_length=2, max_length=100)
    shipping_postal_code: str = Field(min_length=4, max_length=10)
    notes: str | None = None


class OrderOut(ORMModel):
    id: int
    order_number: str
    customer_id: int
    status: str
    payment_status: str
    subtotal: Decimal
    delivery_fee: Decimal
    total: Decimal


class FulfilmentCreate(BaseModel):
    supplier_id: int
    status: str = "pending"


class FulfilmentUpdate(BaseModel):
    status: str = Field(pattern="^(pending|submitted|dispatched|delivered|cancelled|failed)$")
    tracking_number: str | None = Field(default=None, max_length=100)


class PaymentUpdate(BaseModel):
    payment_status: str = Field(pattern="^(unpaid|pending|paid|failed|refunded)$")


class AnalyticsSummary(BaseModel):
    published_products: int
    draft_products: int
    confirmed_suppliers: int
    candidate_suppliers: int
    customer_count: int
    order_count: int
    paid_order_count: int
    paid_revenue: Decimal
    unpaid_order_value: Decimal


class CompetitorPriceCreate(BaseModel):
    competitor: str = Field(min_length=2, max_length=100)
    product_name: str = Field(min_length=2, max_length=250)
    price: Decimal = Field(gt=0)
    product_url: str | None = None
    observed_at: date
    source_notes: str | None = None


class CompetitorPriceOut(ORMModel):
    id: int
    competitor: str
    product_name: str
    price: Decimal
    product_url: str | None
    observed_at: date
    source_notes: str | None
