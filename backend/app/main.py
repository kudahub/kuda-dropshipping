from datetime import datetime
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import (
    Category,
    CompetitorPrice,
    Customer,
    Fulfilment,
    Inventory,
    Order,
    OrderItem,
    Product,
    Supplier,
)
from app.schemas import (
    CategoryOut,
    CompetitorPriceCreate,
    CompetitorPriceOut,
    CustomerCreate,
    CustomerOut,
    CashFlowRequest,
    CashFlowResponse,
    DeliveryRequest,
    DeliveryResponse,
    FulfilmentCreate,
    FulfilmentUpdate,
    InventoryUpdate,
    OrderCreate,
    OrderOut,
    PaymentUpdate,
    AnalyticsSummary,
    ProductCreate,
    ProductOut,
    ProfitRequest,
    ProfitResponse,
    SupplierCreate,
    SupplierOut,
)

settings = get_settings()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Internal catalogue, supplier and fulfilment foundation.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "environment": settings.environment}


@app.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


@app.post("/suppliers", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db)):
    existing = db.query(Supplier).filter(Supplier.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Supplier already exists")
    if payload.direct_fulfilment_confirmed and not payload.evidence_url:
        raise HTTPException(
            status_code=422,
            detail="Evidence URL is required for confirmed direct fulfilment",
        )
    supplier = Supplier(**payload.model_dump())
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


@app.get("/suppliers", response_model=list[SupplierOut])
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(Supplier).order_by(Supplier.name).all()


@app.post("/products", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    category = db.get(Category, payload.category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    if payload.supplier_id is not None and not db.get(Supplier, payload.supplier_id):
        raise HTTPException(status_code=404, detail="Supplier not found")
    if db.query(Product).filter(Product.slug == payload.slug).first():
        raise HTTPException(status_code=409, detail="Product slug already exists")
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get("/products", response_model=list[ProductOut])
def list_products(published_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(Product)
    if published_only:
        query = query.filter(Product.published.is_(True))
    return query.order_by(Product.name).all()


@app.post("/customers", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.email == payload.email.lower()).first()
    if existing:
        return existing
    customer = Customer(
        email=payload.email.lower(),
        full_name=payload.full_name,
        phone=payload.phone,
        marketing_consent=payload.marketing_consent,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@app.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(
        Customer.email == payload.customer.email.lower()
    ).first()
    if not customer:
        customer = Customer(
            email=payload.customer.email.lower(),
            full_name=payload.customer.full_name,
            phone=payload.customer.phone,
            marketing_consent=payload.customer.marketing_consent,
        )
        db.add(customer)
        db.flush()

    subtotal = Decimal("0")
    line_items: list[OrderItem] = []
    for line in payload.items:
        product = db.get(Product, line.product_id)
        if not product or not product.published:
            raise HTTPException(
                status_code=422,
                detail=f"Product {line.product_id} is not published",
            )
        inventory = db.query(Inventory).filter(
            Inventory.product_id == line.product_id
        ).first()
        if not inventory or inventory.quantity < line.quantity:
            raise HTTPException(
                status_code=409,
                detail=f"Insufficient stock for product {line.product_id}",
            )
        if product.retail_price is None:
            raise HTTPException(
                status_code=422,
                detail=f"Product {line.product_id} has no retail price",
            )
        subtotal += product.retail_price * line.quantity
        inventory.quantity -= line.quantity
        line_items.append(
            OrderItem(
                product_id=line.product_id,
                quantity=line.quantity,
                unit_price=product.retail_price,
            )
        )

    total = subtotal + payload.delivery_fee
    order = Order(
        order_number=f"KDA-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}",
        customer_id=customer.id,
        status="pending",
        payment_status="unpaid",
        subtotal=subtotal,
        delivery_fee=payload.delivery_fee,
        total=total,
        notes=payload.notes,
        shipping_address=payload.shipping_address,
        shipping_province=payload.shipping_province,
        shipping_postal_code=payload.shipping_postal_code,
    )
    db.add(order)
    db.flush()
    for line in line_items:
        line.order_id = order.id
        db.add(line)
    db.commit()
    db.refresh(order)
    return order


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.put("/orders/{order_id}/payment")
def update_order_payment(
    order_id: int,
    payload: PaymentUpdate,
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if payload.payment_status == "paid" and order.status == "cancelled":
        raise HTTPException(status_code=422, detail="A cancelled order cannot be paid")
    order.payment_status = payload.payment_status
    if payload.payment_status == "paid":
        order.status = "confirmed"
    if payload.payment_status == "failed":
        order.status = "payment_failed"
    if payload.payment_status == "refunded":
        order.status = "refunded"
    db.commit()
    db.refresh(order)
    return {
        "id": order.id,
        "status": order.status,
        "payment_status": order.payment_status,
    }


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status in {"cancelled", "refunded"}:
        raise HTTPException(status_code=409, detail="Order is already closed")
    if any(
        fulfilment.status in {"dispatched", "delivered"}
        for fulfilment in order.fulfilments
    ):
        raise HTTPException(
            status_code=422,
            detail="A dispatched or delivered order cannot be cancelled automatically",
        )
    for line in order.items:
        inventory = db.query(Inventory).filter(
            Inventory.product_id == line.product_id
        ).first()
        if inventory:
            inventory.quantity += line.quantity
    order.status = "cancelled"
    if order.payment_status == "paid":
        order.payment_status = "refunded"
    db.commit()
    db.refresh(order)
    return {
        "id": order.id,
        "status": order.status,
        "payment_status": order.payment_status,
    }


@app.post("/orders/{order_id}/fulfilments")
def create_fulfilment(
    order_id: int,
    payload: FulfilmentCreate,
    db: Session = Depends(get_db),
):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.payment_status != "paid":
        raise HTTPException(status_code=422, detail="Payment must be confirmed first")
    supplier = db.get(Supplier, payload.supplier_id)
    if not supplier or not supplier.direct_fulfilment_confirmed:
        raise HTTPException(status_code=422, detail="Supplier fulfilment is not confirmed")
    fulfilment = Fulfilment(
        order_id=order_id,
        supplier_id=payload.supplier_id,
        status=payload.status,
    )
    db.add(fulfilment)
    db.commit()
    db.refresh(fulfilment)
    return {
        "id": fulfilment.id,
        "order_id": fulfilment.order_id,
        "supplier_id": fulfilment.supplier_id,
        "status": fulfilment.status,
    }


@app.put("/fulfilments/{fulfilment_id}")
def update_fulfilment(
    fulfilment_id: int,
    payload: FulfilmentUpdate,
    db: Session = Depends(get_db),
):
    fulfilment = db.get(Fulfilment, fulfilment_id)
    if not fulfilment:
        raise HTTPException(status_code=404, detail="Fulfilment not found")
    fulfilment.status = payload.status
    if payload.tracking_number:
        fulfilment.tracking_number = payload.tracking_number
    if payload.status == "dispatched":
        fulfilment.dispatched_at = datetime.utcnow()
    if payload.status == "delivered":
        fulfilment.delivered_at = datetime.utcnow()
    db.commit()
    db.refresh(fulfilment)
    return {
        "id": fulfilment.id,
        "order_id": fulfilment.order_id,
        "status": fulfilment.status,
        "tracking_number": fulfilment.tracking_number,
    }


@app.post("/profit/calculate", response_model=ProfitResponse)
def calculate_profit(payload: ProfitRequest):
    payment_fee = payload.retail_price * payload.payment_fee_rate
    refund_allowance = payload.retail_price * payload.refund_allowance_rate
    gross_profit = payload.retail_price - payload.supplier_cost
    net_contribution = (
        gross_profit - payload.delivery_cost - payment_fee - refund_allowance
    )
    gross_margin = (
        gross_profit / payload.retail_price * Decimal("100")
        if payload.retail_price
        else Decimal("0")
    )
    net_margin = (
        net_contribution / payload.retail_price * Decimal("100")
        if payload.retail_price
        else Decimal("0")
    )
    break_even_units = (
        payload.monthly_fixed_cost / net_contribution
        if net_contribution > 0
        else Decimal("0")
    )
    return ProfitResponse(
        gross_profit=gross_profit.quantize(Decimal("0.01")),
        gross_margin_pct=gross_margin.quantize(Decimal("0.01")),
        net_contribution=net_contribution.quantize(Decimal("0.01")),
        net_margin_pct=net_margin.quantize(Decimal("0.01")),
        break_even_units=break_even_units.quantize(Decimal("0.01")),
    )


@app.post("/delivery/calculate", response_model=DeliveryResponse)
def calculate_delivery(payload: DeliveryRequest):
    billable_weight = max(payload.weight_kg, payload.volumetric_kg)
    zone_multiplier = {
        "local": Decimal("0.85"),
        "regional": Decimal("1.00"),
        "national": Decimal("1.35"),
    }[payload.zone]
    cost = (payload.base_fee + payload.per_kg_fee * billable_weight) * zone_multiplier
    return DeliveryResponse(
        province=payload.province.strip(),
        billable_weight_kg=billable_weight.quantize(Decimal("0.01")),
        delivery_cost=cost.quantize(Decimal("0.01")),
    )


@app.get("/analytics/summary", response_model=AnalyticsSummary)
def analytics_summary(db: Session = Depends(get_db)):
    published_products = db.query(Product).filter(Product.published.is_(True)).count()
    draft_products = db.query(Product).filter(Product.published.is_(False)).count()
    confirmed_suppliers = db.query(Supplier).filter(
        Supplier.direct_fulfilment_confirmed.is_(True)
    ).count()
    candidate_suppliers = db.query(Supplier).filter(
        Supplier.direct_fulfilment_confirmed.is_(False)
    ).count()

    all_orders = db.query(Order).all()
    paid_orders = [order for order in all_orders if order.payment_status == "paid"]
    unpaid_orders = [order for order in all_orders if order.payment_status != "paid"]
    paid_revenue = sum(
        (order.total for order in paid_orders),
        start=Decimal("0"),
    )
    unpaid_value = sum(
        (order.total for order in unpaid_orders),
        start=Decimal("0"),
    )
    return AnalyticsSummary(
        published_products=published_products,
        draft_products=draft_products,
        confirmed_suppliers=confirmed_suppliers,
        candidate_suppliers=candidate_suppliers,
        customer_count=db.query(Customer).count(),
        order_count=len(all_orders),
        paid_order_count=len(paid_orders),
        paid_revenue=paid_revenue.quantize(Decimal("0.01")),
        unpaid_order_value=unpaid_value.quantize(Decimal("0.01")),
    )


@app.post("/cashflow/project", response_model=CashFlowResponse)
def project_cash_flow(payload: CashFlowRequest):
    net_cash_flow = (
        payload.monthly_revenue
        - payload.monthly_cost_of_goods
        - payload.monthly_delivery_cost
        - payload.monthly_payment_fees
        - payload.monthly_fixed_cost
        - payload.monthly_refunds
    )
    closing_cash = payload.opening_cash + net_cash_flow
    gross_cost = (
        payload.monthly_cost_of_goods
        + payload.monthly_delivery_cost
        + payload.monthly_payment_fees
        + payload.monthly_fixed_cost
        + payload.monthly_refunds
    )
    break_even_revenue = gross_cost
    return CashFlowResponse(
        net_cash_flow=net_cash_flow.quantize(Decimal("0.01")),
        closing_cash=closing_cash.quantize(Decimal("0.01")),
        break_even_revenue=break_even_revenue.quantize(Decimal("0.01")),
    )


@app.put("/products/{product_id}/inventory")
def update_inventory(
    product_id: int, payload: InventoryUpdate, db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    inventory = db.query(Inventory).filter(Inventory.product_id == product_id).first()
    if not inventory:
        inventory = Inventory(product_id=product_id)
        db.add(inventory)
    inventory.quantity = payload.quantity
    inventory.source = payload.source
    db.commit()
    db.refresh(inventory)
    return {
        "product_id": product_id,
        "quantity": inventory.quantity,
        "source": inventory.source,
    }


@app.post("/products/{product_id}/publish")
def publish_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.supplier_id is None:
        raise HTTPException(status_code=422, detail="Supplier is required")
    supplier = db.get(Supplier, product.supplier_id)
    if not supplier or not supplier.direct_fulfilment_confirmed:
        raise HTTPException(
            status_code=422,
            detail="Supplier direct fulfilment is not confirmed",
        )
    if not supplier.evidence_url:
        raise HTTPException(status_code=422, detail="Supplier evidence URL is missing")
    if product.supplier_cost is None or product.retail_price is None:
        raise HTTPException(status_code=422, detail="Cost and retail price are required")
    inventory = db.query(Inventory).filter(Inventory.product_id == product_id).first()
    if not inventory or inventory.quantity < 1:
        raise HTTPException(status_code=422, detail="Confirmed stock is required")
    product.status = "active"
    product.published = True
    db.commit()
    db.refresh(product)
    return ProductOut.model_validate(product)


@app.post(
    "/competitor-prices",
    response_model=CompetitorPriceOut,
    status_code=status.HTTP_201_CREATED,
)
def create_competitor_price(
    payload: CompetitorPriceCreate, db: Session = Depends(get_db)
):
    existing = (
        db.query(CompetitorPrice)
        .filter(
            CompetitorPrice.competitor == payload.competitor,
            CompetitorPrice.product_name == payload.product_name,
            CompetitorPrice.observed_at == payload.observed_at,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Competitor price already recorded for this product and date",
        )
    observation = CompetitorPrice(**payload.model_dump())
    db.add(observation)
    db.commit()
    db.refresh(observation)
    return observation


@app.get("/competitor-prices", response_model=list[CompetitorPriceOut])
def list_competitor_prices(
    competitor: str | None = None,
    product_name: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(CompetitorPrice)
    if competitor:
        query = query.filter(CompetitorPrice.competitor == competitor)
    if product_name:
        query = query.filter(CompetitorPrice.product_name.ilike(f"%{product_name}%"))
    return query.order_by(
        CompetitorPrice.observed_at.desc(),
        CompetitorPrice.competitor,
        CompetitorPrice.product_name,
    ).all()
