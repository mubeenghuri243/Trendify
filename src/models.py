from src.config import db 

from datetime import datetime 
class Users(db.Model):
    __tablename__="users"
    id=db.Column(db.String(36) , primary_key=True )
    name=db.Column(db.String(100), nullable=False)
    email=db.Column(db.String(200),  unique=True , nullable=False)
    password=db.Column(db.String(200),  nullable=False)
    phone=db.Column(db.String(20), nullable=True)
    is_admin=db.Column(db.Boolean , default=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow )
    is_active=db.Column(db.Boolean, default=True )

class Categories(db.Model):
    __tablename__="categories"
    id=db.Column(db.String(36), primary_key=True)
    name=db.Column(db.String(100), nullable=False)
    parent_id=db.Column(db.String(36), db.ForeignKey('categories.id'), nullable=True)
    slug=db.Column(db.String(100), unique=True,  nullable=False)
    
  
class Products(db.Model):
    __tablename__="products"
    id=db.Column(db.String(36) ,  primary_key=True)
    product_name=db.Column(db.String(100) , nullable=False)
    category_id=db.Column(db.String(36) , db.ForeignKey('categories.id'), nullable=False)
    # brand_id=db.Column(db.String(36), db.ForeignKey('brands.id'), nullable=True)
    product_description=db.Column(db.Text, nullable=False)
    core_instructions=db.Column(db.Text, nullable=False)
    gender=db.Column(db.String(10) , nullable=False)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)
    products_variants = db.relationship(
        "Products_variants",
        backref="product",
        lazy=True,
        cascade="all, delete-orphan"
    )
    
class Products_variants(db.Model):
    __tablename__="products_variants"
    p_variants_id=db.Column(db.String(36) , primary_key=True)
    product_id=db.Column(db.String(36), db.ForeignKey('products.id', ondelete='CASCADE') , nullable=False)
    color=db.Column(db.String(100) , nullable=False)
    size=db.Column(db.String(10) , nullable=False)
    price=db.Column(db.Float , nullable=False)
    sku=db.Column(db.String(100), unique=True, nullable=False )#     SKU = Stock Keeping Unit-->Yeh har product variant ka ek unique code hota hai jo warehouse aur system mein use hota hai.
    product_images = db.relationship(
        "Product_image",
        backref="variant",
        lazy=True,
        cascade="all, delete-orphan"
        )
    product_inventory = db.relationship(
        "Product_inventory",
        backref="variant",
        lazy=True,
        cascade="all, delete-orphan"
        )
    cart_items = db.relationship(
        "Cart_items",
        back_populates="variant",
        lazy=True,
        cascade="all, delete-orphan",
        foreign_keys="Cart_items.p_variants_id"
        )


class Product_image(db.Model):
    __tablename__="product_image"
    id=db.Column(db.String(36),primary_key=True)
    p_variants_id=db.Column(db.String(36), db.ForeignKey('products_variants.p_variants_id'), nullable =False)
    image_url=db.Column(db.String(500) , nullable=False)
    is_primary=db.Column(db.Boolean, default=False) # kaunsi image pehle dikhegi listing mein
                         
class Product_inventory(db.Model):
    __tablename__="product_inventory"
    id=db.Column(db.String(36), primary_key=True) 
    p_variants_id=db.Column(db.String(36), db.ForeignKey('products_variants.p_variants_id') , nullable=False)
    stock_quantity=db.Column(db.Integer, nullable=False , default=0)
    
class Cart(db.Model):
    __tablename__="cart"
    id=db.Column(db.String(36), primary_key=True)
    user_id=db.Column(db.String(36), db.ForeignKey('users.id') , nullable=True)
    # product_id=db.Column(db.Integer, db.Foreignkey('Products.id') , nullable=False)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)
    
class Cart_items(db.Model):
    __tablename__="cart_items"
    id=db.Column(db.String(36), primary_key=True)
    cart_id=db.Column(db.String(36), db.ForeignKey('cart.id') , nullable=False)
    p_variants_id=db.Column(db.String(36), db.ForeignKey('products_variants.p_variants_id') ,nullable=False)
    quantity=db.Column(db.Integer , nullable=False)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)
    variant = db.relationship(
        "Products_variants",
        back_populates="cart_items",
        foreign_keys=[p_variants_id],
        lazy="joined"
    )
    
class Orders(db.Model):
    __tablename__="orders"
    order_id=db.Column(db.String(36) , primary_key=True)
    user_id=db.Column(db.String(36) , db.ForeignKey('users.id'), nullable=True)
    total_amount=db.Column(db.Float, nullable=False)
    status=db.Column(db.String(100) , nullable=False)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)
    address_id=db.Column(db.String(36) , db.ForeignKey('addresses.add_id'), nullable=False)
    
    
class Order_items(db.Model):
    __tablename__="order_items"
    o_items_id=db.Column(db.String(36) , primary_key=True)
    order_id=db.Column(db.String(36) , db.ForeignKey('orders.order_id'), nullable=False)
    p_variants_id=db.Column(db.String(36), db.ForeignKey('products_variants.p_variants_id') ,nullable=False)
    quantity=db.Column(db.Integer , nullable=False)
    price=db.Column(db.Float , nullable=False)
    created_at=db.Column(db.DateTime , default=datetime.utcnow)

class Payments(db.Model):
    __tablename__="payments"
    pay_id=db.Column(db.String(36) , primary_key=True)
    order_id=db.Column(db.String(36), db.ForeignKey('orders.order_id'), nullable=False)
    status=db.Column(db.String(100) , nullable=False)
    payment_methods=db.Column(db.String(50), nullable=False)
    transaction_id=db.Column(db.String(100), unique=True , nullable=True)


class Addresses(db.Model):
    __tablename__="addresses"
    add_id=db.Column(db.String(36), primary_key=True)
    user_id=db.Column(db.String(36), db.ForeignKey('users.id'), nullable=True)
    city=db.Column(db.String(100) , nullable=False)
    postal_code=db.Column(db.String(20) , nullable=False )
    address_line=db.Column(db.String(300) , nullable=False)


class Reviews(db.Model):
    __tablename__="reviews"
    id=db.Column(db.String(36), primary_key=True)
    user_id=db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    product_id=db.Column(db.String(36), db.ForeignKey('products.id') , nullable=False)
    rating=db.Column(db.Integer, nullable=False)
    comments=db.Column(db.String(100) , nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)
    
class Brands(db.Model):
    __tablename__="brands"
    id=db.Column(db.String(36), primary_key=True)
    brand_name=db.Column(db.String(100), nullable=False)
    logo_url=db.Column(db.String(500) , nullable=True)
    description=db.Column(db.String(200) , nullable=False)
    
class Wishlist(db.Model):
    __tablename__="wishlist"
    id=db.Column(db.String(36), primary_key=True)
    user_id=db.Column(db.String(36) , db.ForeignKey('users.id'), nullable=False)
    product_id=db.Column(db.String(36), db.ForeignKey('products.id') , nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)
    
class Coupons(db.Model):
    __tablename__="coupons"
    id=db.Column(db.String(36), primary_key=True)
    code=db.Column(db.String(50), unique=True, nullable=False )
    discount_type=db.Column(db.String(20) , nullable=False)
    discount_value=db.Column(db.Float , nullable=False)
    min_oder_amount=db.Column(db.Float , nullable=True)
    expiry_date=db.Column(db.DateTime , nullable=True)
    is_active=db.Column(db.Boolean , default=True)
    
    
    
    
    

    


    
    
    

    
    
    
    

    
    
    
    
    
    
    