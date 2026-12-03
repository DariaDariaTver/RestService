import pytest
from typing import Annotated, Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker, Session

from app.main import app
from app.database import Base, get_db

from app.models.category import Category
from app.models.user import User
from app.models.category import Category
from app.models.product import Product
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_status import OrderStatus
from app.models.role import Role
from app.models.payment_method import PaymentMethod
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.address import Address

engine = create_engine("sqlite://",
                       connect_args={"check_same_thread": False},
                       poolclass=StaticPool)

TestingSessionLocal = sessionmaker(autocommit=False,
                                   autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    user_role = Role(name="user")
    db.add(user_role)
    db.add(OrderStatus(name="new"))
    db.add(OrderStatus(name="processing"))
    db.add(OrderStatus(name="delivered"))
    db.add(OrderStatus(name="cancelled"))
    db.commit()
    try:
        yield db
    finally:
        db.close()
    Base.metadata.drop_all(bind=engine)
    
@pytest.fixture(scope="function")
def client(
    db_session: Annotated[Session, pytest.fixture]) -> Generator[TestClient, None, None]:
        def override_get_db():
            try:
                yield db_session
            finally:
                pass
        app.dependency_overrides[get_db] = override_get_db
        with TestClient(app) as c:
            yield c
        app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def auth_headers(client: TestClient) -> dict:
    payload = {
        "email": "test_auth@mail.ru",
        "password": "testtest123",
        "name": "Auth User",
        "phone": "+79998887766"
    }
    client.post("/auth/register", json=payload)
    login_resp = client.post("/auth/login", json={
        "email": payload["email"],
        "password": payload["password"]
    })
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="function")
def product_id(db_session: Session) -> int:
    category = Category(name="Супы", is_visible=True)
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    product = Product(
        name="Борщ",
        price=350.00,
        category_id=category.id,
        is_available=True,
        weight=300.00
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product.id

@pytest.fixture(scope="function")
def admin_headers(client: TestClient, db_session: Session) -> dict:
    stmt = select(Role).where(Role.name == "admin")
    admin_role = db_session.execute(stmt).scalars().first()
    if not admin_role:
        admin_role = Role(name="admin")
        db_session.add(admin_role)
        db_session.commit()
        db_session.refresh(admin_role)
    payload = {
        "email": "admin_test@mail.ru",
        "password": "adminpassword",
        "name": "Admin User",
        "phone": "+79990000000"
    }
    client.post("/auth/register", json=payload)

    user_stmt = select(User).where(User.email == payload["email"])
    user = db_session.execute(user_stmt).scalars().first()
    user.role_id = admin_role.id
    db_session.commit()
    db_session.refresh(user)

    login_resp = client.post("/auth/login", json={
        "email": payload["email"],
        "password": payload["password"]
    })
    token = login_resp.json()["access_token"]

    print(f"DEBUG TOKEN: {token}")
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture(scope="function")
def address_id(db_session: Session) -> int:
    user_stmt = select(User).where(User.email == "test_auth@mail.ru")
    user = db_session.execute(user_stmt).scalars().first()
    assert user is not None

    address = Address(
        user_id=user.id,
        city="Тверь",
        street="Фарафоновой",
        house="1",
        apartment="11",
        is_default=True)
    db_session.add(address)
    db_session.commit()
    db_session.refresh(address)
    return address.id

@pytest.fixture(scope="function")
def payment_method_id(db_session: Session) -> int:
    payment = PaymentMethod(name="card")
    db_session.add(payment)
    db_session.commit()
    db_session.refresh(payment)
    return payment.id

@pytest.fixture(scope="function")
def category_id(db_session: Session) -> int:
    category = Category(name="Новая категория", is_visible=True)
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category.id