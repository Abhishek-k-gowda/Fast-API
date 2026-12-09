from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import session, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

# Create database tables
database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "Welcome to abhi trac"


products = [
    Product(id=1, name="phone", description="budget phone", price=99, quantity=10),
    Product(id=2, name="laptop", description="gaming laptop", price=899, quantity=15),
    Product(id=3, name="Table", description="Dining table", price=500, quantity=5),
    Product(id=4, name="Bike", description="ADV bike", price=2000, quantity=1),
]


# Database connection
def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()


# Initialize database
def init_db():
    db = session()
    try:
        count = db.query(database_models.Product).count()

        if count == 0:
            for product in products:
                db.add(database_models.Product(**product.model_dump()))

            db.commit()
    finally:
        db.close()


init_db()


# GET all products
@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):

    db_products = db.query(database_models.Product).all()

    return db_products


# GET product by ID
@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):

    db_product = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if db_product:
        return db_product

    return "product not found"


# POST - Add product
@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):

    new_product = database_models.Product(**product.model_dump())

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


# PUT - Update product
@app.put("/products/{id}")
def update_product(id: int, product: Product, db: Session = Depends(get_db)):

    db_product = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity

        db.commit()

        return "Product updated"

    else:
        return "no product found"


# DELETE - Delete product
@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):

    db_product = db.query(database_models.Product).filter(
        database_models.Product.id == id
    ).first()

    if db_product:
        db.delete(db_product)
        db.commit()

        return "successfully deleted"

    else:
        return "Product not found"