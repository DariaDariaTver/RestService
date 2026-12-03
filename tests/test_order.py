from app.models.product import Product
from app.models.payment_method import PaymentMethod
from app.models.order import Order
from app.models.order_status import OrderStatus
from decimal import Decimal
from sqlalchemy import select, func

def test_create_order_with_two_items(
        client,
        auth_headers,
        product_id,
        address_id,
        payment_method_id,
        db_session):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2},
                        headers=auth_headers)
    product2 = Product(name="Салат", price=400.00,
                       category_id=1, is_available=True, weight=300.00)
    db_session.add(product2)
    db_session.commit()
    db_session.refresh(product2)

    client.post("/cart/items", json={"product_id": product_id, "quantity": 1},
                        headers=auth_headers)

    response = client.post("/orders", json = {
        "address_id": address_id,
        "payment_method_id": payment_method_id,
        "comment": "Без лука"},
        headers=auth_headers)

    assert response.status_code == 201
    order_data = response.json()
    orders_in_db = db_session.scalar(select(func.count()).select_from(Order))
    assert orders_in_db == 1

    assert len(order_data["items"]) == 1

    assert Decimal(order_data["subtotal"]) == 1050.00

    cart_resp = client.get("/cart", headers=auth_headers)
    assert len(cart_resp.json()["items"]) == 0