from flask import Blueprint  , render_template , session  , redirect , url_for , request
from src.config import db
checkout_bp=Blueprint('checkout' , __name__)
from src.config import stripe_public_key
import stripe
import uuid

from src.models import Cart_items , Addresses , Orders , Order_items , Payments , Cart

@checkout_bp.route("/" , methods=["POST" , 'GET'])
def index():
    cart_items = []
    total_amount = 0
    cart_id = session.get("cart_id")
    
    if cart_id:
        cart_items = db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id == cart_id)).scalars().all()
        total_amount = sum(
            cart_item.variant.price * cart_item.quantity
            for cart_item in cart_items
        )
   
    return render_template("checkout.html", public_key=stripe_public_key, cart_items=cart_items, total_amount=total_amount)


@checkout_bp.route("/create_checkout_session" , methods=['POST'])
def create_checkout_session():
    try:
        cart_id=session.get("cart_id")
        if cart_id:
            cart_items=db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id==cart_id)).scalars().all()
            line_items=[]
            for car_item in cart_items:
                line_items.append({
                    'price_data':{
                        'currency':'usd',
                        'product_data':{'name':car_item.variant.product.product_name},
                        'unit_amount':int(car_item.variant.price*100),
                        
                        
                    },
                    'quantity':car_item.quantity
                })
            stripe_session=stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=url_for('checkout.payment_success', _external=True) +'?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=url_for('checkout.payment_cancel' , _external=True)
            )
            return redirect(stripe_session.url)
            
    except Exception as e:
        return (f"error:{e}")
    

@checkout_bp.route("/payment_success")
def payment_success():
    session_id=request.args.get("session_id")
    total_amount=0
    order=None
    order_items_list=[]
    payments=None
    cart_id=session.get("cart_id")
    
    if cart_id:
        
        cart_items=db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id==cart_id)).scalars().all()
        total_amount=sum(
           cart_item.variant.price*cart_item.quantity
           for cart_item in cart_items
           )
        
        order=Orders(
            order_id=str(uuid.uuid4()),
            user_id=session.get("id"),
            total_amount=total_amount,
            status="paid",
            address_id=session.get("address_id")
        )
        db.session.add(order)
        db.session.commit()
       
        for cart_item in cart_items:
            order_item=Order_items(
                 o_items_id=str(uuid.uuid4()),
                 order_id=order.order_id,
                 p_variants_id=cart_item.variant.p_variants_id,
                 quantity=cart_item.quantity,
                 price=cart_item.variant.price
            )
            db.session.add(order_item)
            order_items_list.append(order_item)
            db.session.commit()
      
        payments=Payments(
             pay_id=str(uuid.uuid4()),
             order_id=order.order_id,
             status=order.status,
             payment_methods="card",
             transaction_id=request.args.get("session_id")
        )
        db.session.add(payments)
        db.session.commit()
        for cart_item in cart_items:
            db.session.delete(cart_item)
        db.session.commit()
        cart=db.session.get(Cart , cart_id)
        db.session.delete(cart)
        db.session.commit()
        session.pop("cart_id")
    
        
        
    return render_template("payment_success.html" , session_id=session_id , total_amount=total_amount , order=order , order_items=order_items_list , payments=payments)


@checkout_bp.route("/payment_cancel")
def payment_cancel():
    return render_template("payment_cancel.html")



@checkout_bp.route("/save_address" , methods=['POST'])
def save_address():
   
    
    add_address=Addresses(
        add_id=str(uuid.uuid4()),
        city=request.form.get("city"),
        postal_code=request.form.get("postal_code"),
        address_line=request.form.get("address_line"),
        user_id=session.get('id')
            
    )
    db.session.add(add_address)
    db.session.commit()
    session["address_id"]=add_address.add_id
    try:
        cart_id=session.get("cart_id")
        if cart_id:
            cart_items=db.session.execute(db.select(Cart_items).filter(Cart_items.cart_id==cart_id)).scalars().all()
            line_items=[]
            for cart_item in cart_items:
                line_items.append({
                    'price_data':{
                        'currency':'usd',
                        'product_data':{'name':cart_item.variant.product.product_name},
                        'unit_amount':int(cart_item.variant.price*100),
                                
                                
                    },
                    'quantity':cart_item.quantity
                    })
            stripe_session=stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=url_for('checkout.payment_success', _external=True) +'?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=url_for('checkout.payment_cancel' , _external=True)
            )
            return redirect(stripe_session.url)
                    
    except Exception as e:
                return (f"error:{e}")
        
        
        
