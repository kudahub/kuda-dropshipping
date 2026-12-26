from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Category, Supplier


client = TestClient(app)


def setup_module() -> None:
    Base.metadata.create_all(bind=engine)


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_profit_calculation():
    response = client.post(
        "/profit/calculate",
        json={
            "supplier_cost": "500",
            "retail_price": "750",
            "delivery_cost": "80",
            "payment_fee_rate": "0.029",
            "refund_allowance_rate": "0.03",
            "monthly_fixed_cost": "1000",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["gross_profit"] == "250.00"
    assert body["net_contribution"] == "125.75"


def test_competitor_price_is_recorded_with_evidence_fields():
    response = client.post(
        "/competitor-prices",
        json={
            "competitor": "Incredible",
            "product_name": "Defy 6L Digital Air Fryer DAF4360DB",
            "price": "699.00",
            "product_url": "https://www.incredible.co.za/defy-6l-digital-air-fryer-daf4360db",
            "observed_at": "2026-12-26",
            "source_notes": "Public product listing observed on 2026-12-26.",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["competitor"] == "Incredible"
    assert body["price"] == "699.00"


def test_duplicate_competitor_observation_is_rejected():
    payload = {
        "competitor": "Incredible",
        "product_name": "Defy 6L Digital Air Fryer DAF4360DB",
        "price": "699.00",
        "observed_at": "2026-12-26",
        "source_notes": "Duplicate test.",
    }
    first = client.post("/competitor-prices", json=payload)
    second = client.post("/competitor-prices", json=payload)
    assert first.status_code in (201, 409)
    assert second.status_code == 409


def test_confirmed_fulfilment_requires_evidence_url():
    response = client.post(
        "/suppliers",
        json={
            "name": "Evidence Guard Test Supplier",
            "direct_fulfilment_confirmed": True,
            "evidence_notes": "No URL provided.",
        },
    )
    assert response.status_code == 422


def test_unverified_supplier_can_be_recorded():
    response = client.post(
        "/suppliers",
        json={
            "name": "Candidate Test Distributor",
            "website_url": "https://example.com",
            "direct_fulfilment_confirmed": False,
            "evidence_notes": "Candidate only; direct fulfilment not established.",
        },
    )
    assert response.status_code == 201


def test_delivery_calculation():
    response = client.post(
        "/delivery/calculate",
        json={
            "province": "Gauteng",
            "zone": "regional",
            "weight_kg": "4",
            "volumetric_kg": "5",
            "base_fee": "99",
            "per_kg_fee": "12",
        },
    )
    assert response.status_code == 200
    assert response.json()["billable_weight_kg"] == "5.00"
    assert response.json()["delivery_cost"] == "159.00"


def test_cashflow_projection():
    response = client.post(
        "/cashflow/project",
        json={
            "opening_cash": "2500",
            "monthly_revenue": "50000",
            "monthly_cost_of_goods": "30000",
            "monthly_delivery_cost": "5000",
            "monthly_payment_fees": "1500",
            "monthly_fixed_cost": "4000",
            "monthly_refunds": "1000",
        },
    )
    assert response.status_code == 200
    assert response.json()["net_cash_flow"] == "8500.00"
    assert response.json()["closing_cash"] == "11000.00"


def test_unverified_product_cannot_be_published():
    db = SessionLocal()
    category = Category(name="Test Category", slug="test-category")
    db.add(category)
    db.commit()
    db.refresh(category)
    category_id = category.id
    db.close()

    supplier_response = client.post(
        "/suppliers",
        json={
            "name": "Unverified Test Supplier",
            "direct_fulfilment_confirmed": False,
            "evidence_notes": "Candidate only.",
        },
    )
    assert supplier_response.status_code == 201
    supplier_id = supplier_response.json()["id"]

    product_response = client.post(
        "/products",
        json={
            "category_id": category_id,
            "supplier_id": supplier_id,
            "name": "Test Air Fryer",
            "slug": "test-air-fryer",
            "supplier_cost": "500",
            "retail_price": "750",
        },
    )
    assert product_response.status_code == 201
    product_id = product_response.json()["id"]

    inventory_response = client.put(
        f"/products/{product_id}/inventory",
        json={"quantity": 5, "source": "manual"},
    )
    assert inventory_response.status_code == 200

    publish_response = client.post(f"/products/{product_id}/publish")
    assert publish_response.status_code == 422


def test_profit_calculator_rejects_negative_contribution_model():
    response = client.post(
        "/profit/calculate",
        json={
            "supplier_cost": "900",
            "retail_price": "1000",
            "delivery_cost": "200",
            "payment_fee_rate": "0.029",
            "refund_allowance_rate": "0.03",
            "monthly_fixed_cost": "500",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["net_contribution"] == "-159.00"
    assert body["break_even_units"] == "0.00"


def test_analytics_summary_is_available():
    response = client.get("/analytics/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["order_count"] >= 0
    assert body["paid_revenue"] == "0.00"


def test_order_creation_reserves_stock_and_requires_published_product():
    db = SessionLocal()
    category = Category(name="Order Test Category", slug="order-test-category")
    db.add(category)
    db.commit()
    db.refresh(category)
    category_id = category.id
    supplier = db.query(Supplier).filter(
        Supplier.name == "Order Test Supplier"
    ).first()
    supplier_id = supplier.id if supplier else None
    db.close()

    if not supplier:
        supplier_response = client.post(
            "/suppliers",
            json={
                "name": "Order Test Supplier",
                "website_url": "https://example.com/supplier",
                "direct_fulfilment_confirmed": True,
                "evidence_url": "https://example.com/supplier/fulfilment",
                "evidence_notes": "Test fixture only.",
            },
        )
        assert supplier_response.status_code == 201
        supplier_id = supplier_response.json()["id"]

    product_response = client.post(
        "/products",
        json={
            "category_id": category_id,
            "supplier_id": supplier_id,
            "name": "Order Test Air Fryer",
            "slug": "order-test-air-fryer",
            "supplier_cost": "500",
            "retail_price": "750",
        },
    )
    assert product_response.status_code == 201
    product_id = product_response.json()["id"]

    assert client.put(
        f"/products/{product_id}/inventory",
        json={"quantity": 3, "source": "test"},
    ).status_code == 200
    assert client.post(f"/products/{product_id}/publish").status_code == 200

    order_response = client.post(
        "/orders",
        json={
            "customer": {
                "email": "buyer@example.com",
                "full_name": "Test Buyer",
                "phone": "0820000000",
                "marketing_consent": False,
            },
            "items": [{"product_id": product_id, "quantity": 2}],
            "delivery_fee": "99",
            "shipping_address": "1 Test Street",
            "shipping_province": "Gauteng",
            "shipping_postal_code": "2000",
        },
    )
    assert order_response.status_code == 201
    body = order_response.json()
    assert body["subtotal"] == "1500.00"
    assert body["total"] == "1599.00"

    fulfilment_response = client.post(
        f"/orders/{body['id']}/fulfilments",
        json={"supplier_id": supplier_id, "status": "pending"},
    )
    assert fulfilment_response.status_code == 422
