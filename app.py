from src.config import create_app
from src.config import db 
from flask import session
from src.routes.categories import categories_bp
from src.routes.products import products_bp
from src.routes.users import users_bp 
from src.routes.cart import cart_bp
from src.routes.checkout import checkout_bp 
from src.routes.address import address_bp
from src.routes.payments import payments_bp
from src.routes.orders import order_bp
from flask import request, jsonify
from src.routes.chatbot import user_query_answer
from src.routes.chatbot import chatbot_bp
from src.routes.products2 import products2_bp
from src.routes.admin import admin_bp

# from src.models import Users, Categories , Products , Products_variants , Product_image , Product_inventory , Cart , Cart_items , Orders , Order_items , Payments , Addresses , Brands, Reviews , Wishlist,Coupons
from src.models import *

app = create_app()
app.register_blueprint(categories_bp)
app.register_blueprint(products_bp)
app.register_blueprint(users_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(checkout_bp)
app.register_blueprint(address_bp)
app.register_blueprint(payments_bp)
app.register_blueprint(order_bp)
app.register_blueprint(chatbot_bp)
app.register_blueprint(products2_bp)
app.register_blueprint(admin_bp)

with app.app_context():
    db.create_all()


@app.context_processor
def inject_cart_count():
    try:
        cart_id = session.get('cart_id')
        if cart_id:
            cart_count = db.session.execute(
                db.select(db.func.sum(Cart_items.quantity)).filter(Cart_items.cart_id == cart_id)
            ).scalar() or 0
        else:
            cart_count = 0
    except Exception:
        cart_count = 0
    return dict(cart_count=cart_count)



@app.route("/qa_page", methods=['POST'])
def qa_page():
    question = request.form.get("question")
    if not question:
        return jsonify({"error": "question is required"})
    try:
        return jsonify({"Response": user_query_answer(question)})
    except Exception as e:
        return jsonify({"error": str(e)})
    
 
        
    


if __name__=='__main__':
    app.run(debug=True)


