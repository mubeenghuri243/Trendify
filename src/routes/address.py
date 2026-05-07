from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash
from src.models import Addresses 
from src.config import db 
from src.models import Users 
import uuid 


address_bp=Blueprint('address' , __name__)

@address_bp.route("/add_address", methods=["POST" , "GET"])
def add_address():
    try:
        if request.method=='POST':
            add_address=Addresses(
                add_id=str(uuid.uuid4()),
                city=request.form.get("city"),
                postal_code=request.form.get("postal_code"),
                address_line=request.form.get("address_line"),
                user_id=session.get("id")
                
                
            )
            db.session.add(add_address)
            db.session.commit()
            return redirect(url_for("address.view_addresses"))
        address=db.session.execute(db.select(Addresses)).scalars().all()
        return render_template("address.html" , address=address)
        
            
    except Exception as e:
        return (f"error:{e}")

@address_bp.route("/view_addresses" , methods=['GET'])
def view_addresses():
    try:
         addresses=db.session.execute(db.select(Addresses)).scalars().all()
         return render_template("address.html" ,addresses=addresses )
    except Exception as e:
        return(f"error:{e}")
      
    
@address_bp.route("/view_address/<string:add_id>", methods=['GET']) 
def view_address(add_id):
    try:
        address=db.get_or_404(Addresses, add_id)
        return render_template("address.html", address=address)
    except Exception as e:
        return(f"error:{e}")
    
@address_bp.route("/view_address_by_user/<string:user_id>" , methods=["GET"])
def view_address_by_user(user_id):
    try:
        view_address=db.session.execute(db.select(Addresses, Users).join(Users, Addresses.user_id ==Users.id ).filter(Addresses.user_id==user_id)).scalars().all()
        return render_template("address.html" , view_address=view_address)
    
    except Exception as e:
        return(f"error:{e}")  


@address_bp.route("/update_address/<string:add_id>" , methods=['POST'])
def update_address(add_id):
    try:
        address_id=db.get_or_404(Addresses , add_id)
        address_id.city=request.form.get("city")
        address_id.postal_code=request.form.get("postal_code")
        address_id.address_line=request.form.get("address_line")
        db.session.commit()
        return redirect(url_for("address.view_address" , add_id=add_id))
    

    except Exception as e:
        return(f"error:{e}")  

@address_bp.route("/remove_address/<string:add_id>", methods=['POST']) 
def remove_address(add_id):
    try:
        address=db.get_or_404(Addresses, add_id)
        db.session.delete(address)
        db.session.commit()
        return redirect(url_for("address.add_address" , add_id =add_id))
    except Exception as e:
        return(f"error:{e}")
    
    