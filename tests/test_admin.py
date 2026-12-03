from decimal import Decimal

def test_update_product(client, admin_headers, product_id):
    """Тест на обновление нескольких полей продукта."""
    update_payload = {
        "name": "Борщ с курицей",
        "price": 500.00,
        "weight": 400.00
    }
    print("DEBUG: ЗАГОЛОВКИ: ", admin_headers)
    response = client.patch(f"/admin/products/{product_id}",
            json=update_payload, headers=admin_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Борщ с курицей"
    assert Decimal(str(data["price"])) == Decimal("500.00")
    assert Decimal(str(data["weight"])) == Decimal("400.00")

def test_update_product_only_category_id(
        client,
        admin_headers,
        product_id,
        category_id):
    update_payload = {"category_id": category_id}

    response = client.patch(f"/admin/products/{product_id}",
                            json=update_payload,
                            headers=admin_headers)

    assert response.status_code == 200
    data = response.json()

    assert data["category_id"] == category_id