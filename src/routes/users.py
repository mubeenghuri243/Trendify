from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash
from src.models import Users
from src.config import db
import uuid
users_bp=Blueprint('users' , __name__)

@users_bp.route("/")
def index():
    return redirect(url_for("categories.home"))

@users_bp.route("/sign_up" , methods=['POST'])
def sign_up():
    if request.method=="POST":
        
        new_user=Users(
            id=str(uuid.uuid4()),
            name=request.form.get("name"),
            email=request.form.get("email"),
            password=request.form.get("password"),
            phone=request.form.get("phone"),
            is_admin=False
        )
        db.session.add(new_user)
        db.session.commit()
        
    return render_template("login.html" , user=new_user)
   
@users_bp.route("/add_admin", methods=['GET', 'POST'])
def add_admin():
    if not session.get('is_admin', False):
        flash("Access denied", "error")
        return redirect(url_for("users.login"))
    
    if request.method == "POST":
        new_admin = Users(
            id=str(uuid.uuid4()),
            name=request.form.get("name"),
            email=request.form.get("email"),
            password=request.form.get("password"),
            phone=request.form.get("phone"),
            is_admin=True
        )
        db.session.add(new_admin)
        db.session.commit()
        flash("Admin added successfully", "success")
        return redirect(url_for("users.user_profile", id=session["id"]))
    
    return render_template("add_admin.html")

@users_bp.route("/login" , methods=['GET' , 'POST'])
def login():
    
    if request.method=="POST":
        
        email=request.form.get("email")
        password=request.form.get("password")
        existing=db.session.execute(db.select(Users).filter(Users.email==email)).scalar_one_or_none()
        if existing:
            if existing.password==password:
                 session["is_admin"]=existing.is_admin
                 session["id"]=existing.id
                 next_url=request.args.get("next")
                 if next_url:
                     return redirect(next_url)
                 if existing.is_admin:
                     return redirect(url_for("admin.dashboard"))
                 return redirect(url_for("categories.home"))
           
            else:
                flash("Invalid Password" , "error")
       
        else:
            flash("Email Not found" , "error")
        
        return redirect(url_for("users.login"))
    return render_template("login.html" )

@users_bp.route("/user_profile/<string:id>", methods=['GET'])
def user_profile(id):
    user=db.get_or_404(Users, id)
    return render_template("profile_detail.html", user=user, is_admin=session.get('is_admin',False ))


@users_bp.route("/update_user/<string:id>" , methods=['POST'])
def update_user(id):
    user=db.get_or_404(Users, id )
    user.name=request.form.get("name")
    user.email=request.form.get("email")
    user.phone=request.form.get("phone")
    db.session.commit()
    return render_template("login.html" , user=user )

@users_bp.route("/remove_user/<string:id>" , methods=['DELETE'])
def remove_user(id):
    user=db.get_or_404(Users,id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted" , "info")
    return redirect(url_for("users.login"))


@users_bp.route("/change_password/<string:id>" , methods=['PUT'])
def change_password(id):
    user=db.get_or_404(Users,id)
    old_password=request.form.get("password")
    if old_password==user.password:
        user.password=request.form.get("new_password")
        db.session.commit()
        flash("Password Change successfully" , "Success")
        return redirect(url_for("users.user_profile" , id=id))
    else: 
        flash("Invalid password" , "error" )
        return redirect(url_for("users.user_profile" , id=id))
        
    
@users_bp.route("/logout")
def logout():
    session.pop('id' , None)
    session.pop('is_admin',None)
    flash("Logout successfully" , "info")
    return redirect(url_for("users.login"))
    

        
   
    
    
   
        


         
    
    
    
    


      
        

   
       
            
   
   



            