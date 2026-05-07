from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash
from src.config import db
import uuid
payments_bp=Blueprint('payments',__name__)
from src.models import Payments , Orders

@payments_bp.route("/view_payments" , methods=["GET"])
def view_payments():
    try:
        
      payments=db.session.execute(db.select(Payments)).scalars().all()
      return render_template("payments.html" , payments=payments)
    except Exception as e:
        return(f"error:{e}")

@payments_bp.route("/view_payment/<string:pay_id>" , methods=['GET'])
def view_payment(pay_id):
    try:
        payments=db.get_or_404(Payments , pay_id)
        return render_template("payments.html" , payments=payments)
    
    except Exception as e:
        return(f"error:{e}")



@payments_bp.route("/view_payment_by_order_id/<string:order_id>" , methods=["GET"])
def view_payment_by_order_id(order_id):
    try:
        payments=db.session.execute(db.select(Payments, Orders).join(Orders, Payments.order_id==Orders.order_id ).filter(Payments.order_id==order_id)).scalars().all()
        return render_template("payments.html" , payments=payments)
    
    except Exception as e:
        return(f"error:{e}")



@payments_bp.route("/update_payment/<string:pay_id>",methods=["POST"])
def update_payment(pay_id):
    try:
        
        payment=db.get_or_404(Payments , pay_id)
        payment.status=request.form.get("status")
        payment.payment_methods=request.form.get("payment_methods")
        db.session.commit()
        return redirect(url_for("payments.view_payment" , pay_id=pay_id))
    
    except Exception as e:
        return(f"error:{e}")
    
    
    
@payments_bp.route("/remove_payment/<string:pay_id>" , methods=['POST'])
def remove_payment(pay_id):
    try:
        payment=db.get_or_404(Payments , pay_id)
        db.session.delete(payment)
        db.session.commit()
        return redirect(url_for("payments.view_payments"))
    
    except Exception as e:
        return(f"error:{e}")


