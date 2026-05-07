from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash
import uuid 
from src.models import Users , Cart , Cart_items , Products_variants
from src.config import db 

cart_bp=Blueprint('cart' , __name__)

@cart_bp.route("/add_cart" , methods=['POST','GET'])
def add_cart():
    try:
        if request.method=="POST":
            add_cart=Cart(
                id=str(uuid.uuid4()),
                user_id=request.form.get("user_id"),
            )
            db.session.add(add_cart)
            db.session.commit()
            return redirect(url_for("cart.view_cart"))
        cart=db.session.execute(db.select(Cart)).scalars().all()
        return render_template("cart.html" , add_cart=cart)
        
    except Exception as e:
        return (f"error:{e}") 

@cart_bp.route("/view_cart/<string:id>", methods=['GET']) 
def view_cart(id):
    try:
        cart=db.get_or_404(Cart, id)
        return render_template("cart.html", cart=cart)
    except Exception as e:
        return(f"error:{e}")
    
@cart_bp.route("/view_cart_by_user/<string:user_id>" , methods=["GET"])
def view_cart_by_user(user_id):
    try:
        view_cart=db.session.execute(db.select(Cart, Users).join(Users, Cart.user_id ==Users.id ).filter(Cart.user_id==user_id)).scalars().all()
        return render_template("cart.html" , view_cart=view_cart)
    
    except Exception as e:
        return(f"error:{e}")  
    


@cart_bp.route("/remove_cart/<string:id>", methods=['POST']) 
def remove_cart(id):
    try:
        cart=db.get_or_404(Cart, id)
        db.session.delete(cart)
        db.session.commit()
        return redirect(url_for("cart.add_cart" , id =id))
    except Exception as e:
        return(f"error:{e}")
    
    
# cart_items 
@cart_bp.route("/add_cart_items" , methods=["GET" , "POST"])
def add_cart_items():
    try:
        if request.method=="POST":
            cart_id = session.get("cart_id")
            if not cart_id:
                cart_id = str(uuid.uuid4())
                session["cart_id"] = cart_id

            user_id = session.get("id") if session.get("id") else None

            cart = db.session.get(Cart, cart_id)
            if not cart:
                cart = Cart(id=cart_id, user_id=user_id)
                db.session.add(cart)
            existing_items=db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id==cart_id ,Cart_items.p_variants_id==request.form.get("p_variants_id"))).scalar_one_or_none()
            if existing_items:
                existing_items.quantity+=1
                db.session.commit()
                return redirect(url_for("cart.view_cart_items"))
            else:
                cart_item = Cart_items(
                    id=str(uuid.uuid4()),
                    cart_id=cart_id,
                    p_variants_id=request.form.get("p_variants_id"),
                    quantity=int(request.form.get("quantity", 1))
                )
                db.session.add(cart_item)
                db.session.commit()
                return redirect(url_for("cart.view_cart_items"))

        cart_id = session.get("cart_id")
        cart = db.session.get(Cart, cart_id) if cart_id else None
        if cart_id:
            cart_items = db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id == cart_id)).scalars().all()
        else:
            cart_items = []
        return render_template("cart_items.html" , cart=cart , cart_items=cart_items)
    except Exception as e:
        return (f"error:{e}")
    
    
@cart_bp.route("/view_cart_items", methods=["GET"])
def view_cart_items():
    try:
        cart_id = session.get("cart_id")
        if cart_id:
            cart_items = db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id == cart_id)).scalars().all()
            cart = db.session.get(Cart, cart_id)
        else:
            cart_items = []
            cart = None
        return render_template("cart_items.html" , cart_items=cart_items, cart=cart)
    except Exception as e:
        return(f"error:{e}")
    

@cart_bp.route("/view_cart_items_by_id/<string:cart_id>", methods=["GET"])
def view_cart_items_by_id(cart_id):
    try:
        view_cart=db.get_or_404(Cart, cart_id)
        return redirect(url_for("cart.view_cart_items" , view_cart=view_cart))
    except Exception as e:
        return(f"error:{e}")

  
  
@cart_bp.route("/update_cart_items/<string:id>" , methods=["POST"])   
def update_cart_items(id):
    try:
        
        cart=db.get_or_404(Cart_items , id)
        cart.quantity=request.form.get("quantity")
        db.session.commit()
        return redirect(url_for("cart.view_cart_items" , id=id))
    except Exception as e:
        return(f"error:{e}")
    
@cart_bp.route("/remove_cart_items_by_id/<string:id>" ,methods=["POST"])
def remove_cart_items(id):
    try:
        cart_items=db.get_or_404(Cart_items , id)
        db.session.delete(cart_items)
        db.session.commit()
        return redirect(url_for("cart.view_cart_items" , id=id))
    except Exception as e:
        return(f"error:{e}")
    
    

@cart_bp.route("/view_cart_items_by_cart_id/<string:cart_id>" , methods=["GET"])
def view_cart_by_cart_id(cart_id):
    try:
        
        view_cart=db.session.execute(db.select(Cart_items , Cart).join(Cart,Cart_items.cart_id==Cart.id).filter(Cart_items.cart_id==cart_id)).scalars().all()
        return render_template("cart_items.html" , view_cart=view_cart)
    except Exception as e:
        return(f"error:{e}")
    
@cart_bp.route("/view_cart_items_by_p_variant_id/<string:p_variant_id>" , methods=["GET"])
def view_cart_by_p_variant_id(p_variant_id):
    try:
        
        view_cart=db.session.execute(db.select(Cart_items ,Products_variants).join(Products_variants, Cart_items.p_variants_id==Products_variants.p_variants_id).filter(Cart_items.p_variants_id==p_variant_id)).scalars().all()
        return render_template("cart_items.html" , view_cart=view_cart)
        
    except Exception as e:
        return(f"error:{e}")
    
# Quantity filter 

@cart_bp.route("/filter_cart_items_by_quantity/<int:quantity_value>", methods=['GET'])
def filter_by_quantity(quantity_value):
    try:
            
        quantity=db.session.execute(db.select(Cart_items).filter(Cart_items.quantity>=quantity_value)).scalars().all()
        return render_template("cart_items.html" , quantity=quantity)
    
    except Exception as e:
        return(f"error:{e}")
