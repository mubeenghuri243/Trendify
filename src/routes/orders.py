from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash 
import uuid
from src.models import Orders , Users , Addresses , Order_items , Payments
from src.config import db 
order_bp=Blueprint('order' , __name__)


# @order_bp.route("/add_order" , methods=["POST" , "GET"])
# def add_order():
#     try:
#         if request.method=="POST":
#             add_order=Orders(
#                 order_id=str(uuid.uuid4()),
#                 user_id=session.get("id"),
#                 total_amount=request.form.get("total_amount"),
#                 status=request.form.get("status"),
#                 address_id=session.get("address_id")
                
                
#             )
#             db.session.add(add_order)
#             db.session.commit()
#             return redirect(url_for("order.view_orders"))
#         orders=db.session.execute(db.select(Orders)).scalars().all()
#         return render_template("order.html" , orders=orders)
#     except Exception as e:
#         return(f"error:{e}")

@order_bp.route("/view_orders", methods=["GET"])
def view_orders():
    try:
        orders=db.session.execute(db.select(Orders)).scalars().all()
        return render_template("order.html" , orders=orders)
    
    except Exception as e:
        return(f"error:{e}")
    
    
@order_bp.route("/view_order/<string:order_id>", methods=['GET']) 
def view_order(order_id):
    try:
        order=db.get_or_404(Orders, order_id )
        return render_template("order.html", order=order)
    except Exception as e:
        return(f"error:{e}")
    
@order_bp.route("/view_order_by_user/<string:user_id>" , methods=["GET"])
def view_order_by_user(user_id):
    try:
        view_order=db.session.execute(db.select(Orders, Users).join(Users, Orders.user_id ==Users.id ).filter(Orders.user_id==user_id)).scalars().all()
        return render_template("order.html" , view_order=view_order)
    
    except Exception as e:
        return(f"error:{e}")

@order_bp.route("/view_order_by_address/<string:address_id>" , methods=["GET"])
def view_order_by_addr(address_id):
    try:
        view_order=db.session.execute(db.select(Orders,Addresses ).join(Addresses, Orders.address_id ==Addresses.add_id ).filter(Orders.address_id==address_id)).scalars().all()
        return render_template("order.html" , view_order=view_order)
    
    except Exception as e:
        return(f"error:{e}")


@order_bp.route("/update_order/<string:order_id>" , methods=['POST'])
def update_order(order_id):
    try:
        order=db.get_or_404(Orders, order_id)
        order.total_amount=request.form.get("total_amount")
        order.status=request.form.get("status")
        db.session.commit()
        return redirect(url_for("order.view_order" , order_id=order_id))
    

    except Exception as e:
        return(f"error:{e}")  

@order_bp.route("/remove_order/<string:order_id>", methods=['POST']) 
def remove_order(order_id):
    try:
        # Delete related order_items
        order_items = db.session.execute(db.select(Order_items).filter(Order_items.order_id == order_id)).scalars().all()
        for item in order_items:
            db.session.delete(item)
        
        # Delete related payments
        payments = db.session.execute(db.select(Payments).filter(Payments.order_id == order_id)).scalars().all()
        for payment in payments:
            db.session.delete(payment)
        
        order=db.get_or_404(Orders, order_id)
        db.session.delete(order)
        db.session.commit()
        return redirect(url_for("order.add_order" , order_id=order_id))
    except Exception as e:
        return(f"error:{e}")


# order_items


@order_bp.route("/view_order_items" , methods=["GET"])
def view_order_items():
    try:
        order_items=db.session.execute(db.select(Order_items)).scalars().all()
        return render_template("order.html" , order_items=order_items)
    
    except Exception as e:
        return(f"error:{e}")
    

@order_bp.route("/view_order_items_by_orde/<string:order_id>", methods=["GET"])
def order_items_by_order(order_id):
    try:
        order_items=db.session.execute(db.select(Order_items , Orders).join(Orders, Order_items.order_id==Orders.order_id).filter(Order_items.order_id==order_id)).scalars().all()
        return render_template("order.html" , order_items=order_items)

    except Exception as e:
        return(f"error:{e}")
    
    
    
