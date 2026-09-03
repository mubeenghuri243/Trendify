from collections import defaultdict
from flask import Blueprint, render_template , redirect , url_for , session , request,  flash

from src.models import Categories
from src.config import db
import uuid
from src.models import Products
from src.models import Products_variants
from src.models import Product_image
from src.models import Product_inventory
from src.models import Cart_items, Order_items


def build_category_tree(categories):
    children_map = defaultdict(list)
    for category in categories:
        children_map[category.parent_id].append(category)

    for child_list in children_map.values():
        child_list.sort(key=lambda c: c.name.lower())

    ordered = []
    visited = set()

    def add_children(parent_id, level=0):
        for category in children_map.get(parent_id, []):
            if category.id in visited:
                continue
            visited.add(category.id)
            prefix = '— ' * level
            ordered.append((category.id, f"{prefix}{category.name}"))
            add_children(category.id, level + 1)

    add_children(None, 0)
    return ordered
products_bp=Blueprint('products' , __name__)
@products_bp.route("/add_products" , methods=['POST' , 'GET'])
def add_products():
    if not session.get("is_admin" , False):
        flash("Access Denied. Admin Only" , "Error" )
        return redirect(url_for("categories.home"))
    try:
        if request.method=='POST':
           product=Products(
               id=str(uuid.uuid4()),
               product_name=request.form.get("product_name"),
               category_id=request.form.get("category_id"),
               
               product_description=request.form.get("product_description"),
               core_instructions=request.form.get("core_instructions"),
               gender=request.form.get("gender")
               
           )
           db.session.add(product)
           db.session.commit()
           return redirect(url_for("products.get_all_products"))
        categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(categories)
        return render_template("add_products.html"  , categories=ordered_categories)
    
    except Exception as e:
        return (f"error:{e}")


@products_bp.route("/view_products" , methods=['GET'])
def get_all_products():
    try:
        products=db.session.execute(db.select(Products)).scalars()
        categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(categories)
        category_map = {category.id: category.name for category in categories}
        is_admin=session.get("is_admin" , False)
        return render_template("show_products.html" , products=products, categories=ordered_categories, category_map=category_map, selected_category=None, is_admin=is_admin)
        
    except Exception as e:
        return (f"error:{e}")

@products_bp.route("/view_product/<string:id>" , methods=['GET'])
def view_product(id):
    try:
        product=db.get_or_404(Products, id)
        if product:
            category=db.session.get(Categories,product.category_id)
            is_admin=session.get("is_admin" , False)
            return render_template("product.html", product=product, category=category, is_admin=is_admin)
    except Exception as e:
        return(f"error:{e}")


@products_bp.route("/update_product/<string:id>" , methods=['PUT'])
def update_product(id):
    try:
        product=db.get_or_404(Products, id)
        product.product_name=request.form.get("name")
        product.product_description=request.form.get("product_description")
        product.core_instructions=request.form.get("core_instructions")
        product.gender=request.form.get("gender")
        db.session.commit()
        return redirect(url_for("products.get_all_products"))
    except Exception as e:
        return (f"error{e}")

@products_bp.route("/remove_product/<string:id>" , methods=['POST', 'DELETE'])
def remove_product(id):  
    if not session.get("is_admin" , False):
        flash("Access Denied. Admin Only" , "Error")
        return redirect(url_for("categories.home"))
    try:
        single_product=db.get_or_404(Products, id)
        
        # Delete cart items referencing this product's variants first
        for variant in single_product.products_variants:
            db.session.execute(
                db.delete(Cart_items).where(Cart_items.p_variants_id == variant.p_variants_id)
            )
        
        # Delete order items referencing this product's variants
        for variant in single_product.products_variants:
            db.session.execute(
                db.delete(Order_items).where(Order_items.p_variants_id == variant.p_variants_id)
            )
        
        # Now delete the product (cascades delete variants, images, inventory)
        db.session.delete(single_product)
        db.session.commit()
        flash("Product deleted successfully!", "success")
        return redirect(url_for("products.get_all_products"))
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting product: {e}", "error")
        return redirect(url_for("products.get_all_products"))


@products_bp.route("/filter_product_by_gender/<string:gender_value>" , methods=["GET"])
def filter_product(gender_value):
    try:
        filter_product=db.session.execute(db.select(Products).filter(Products.gender==gender_value  )).scalars()
        return render_template("product.html", filter_product=filter_product)
    
    
    except Exception as e:
        return(f"error:{e}")


@products_bp.route("/view_product_by_category/<string:category_id>" , methods=["GET"])
def view_product_by_category(category_id):
    try:
        
        categories = db.session.execute(db.select(Categories)).scalars().all()

      
        children_map = defaultdict(list)
        for c in categories:
            children_map[c.parent_id].append(c.id)

       
        category_ids = []
        stack = [category_id]
        while stack:
            cid = stack.pop()
            if cid in category_ids:
                continue
            category_ids.append(cid)
            stack.extend(children_map.get(cid, []))

        
        products = db.session.execute(db.select(Products).filter(Products.category_id.in_(category_ids))).scalars().all()

        ordered_categories = build_category_tree(categories)
        category_map = {category.id: category.name for category in categories}
        selected_category = db.session.get(Categories, category_id)
        is_admin = session.get("is_admin", False)
        return render_template("show_products.html", products=products, categories=ordered_categories, category_map=category_map, selected_category=selected_category, is_admin=is_admin)

    except Exception as e:
        return(f"error:{e}")
    
    
    
    
    
# -----product_variants----

@products_bp.route("/add_product_variants", methods=['POST', 'GET'])
def add_product_variants():
    try:
        if request.method == "POST":
            add_product_var = Products_variants(
                p_variants_id=str(uuid.uuid4()),
                product_id=request.form.get("product_id"),
                color=request.form.get("color"),
                size=request.form.get("size"),
                price=request.form.get("price"),
                sku=request.form.get("sku"),
            )
            db.session.add(add_product_var)
            db.session.commit()
            return redirect(url_for("products.view_product_variants"))

        products = db.session.execute(db.select(Products)).scalars().all()
        product_variants = db.session.execute(db.select(Products_variants)).scalars().all()
        return render_template("product_variants.html", product_variants=product_variants, products=products)
    except Exception as e:
        return (f"error:{e}")

@products_bp.route("/view_product_variants", methods=["GET"])
def view_product_variants():
    try:
        product_variants = db.session.execute(db.select(Products_variants)).scalars()
        products = db.session.execute(db.select(Products)).scalars().all()
        return render_template("product_variants.html", product_variants=product_variants, products=products)
    except Exception as e:
        return (f"error:{e}")
    
@products_bp.route("/view_product_variant/<string:p_variants_id>", methods=['GET']) 
def view_product_variant(p_variants_id):
    try:
        product_variant=db.get_or_404(Products_variants, p_variants_id)
        return render_template("product_variant.html", product_variant=product_variant)
    except Exception as e:
        return(f"error:{e}")


@products_bp.route("/update_product_variant/<string:p_variants_id>" , methods=["POST"])
def update_product_variant(p_variants_id):
    try:
        product_variant=db.get_or_404(Products_variants,p_variants_id)
        product_variant.color=request.form.get("color")
        product_variant.size=request.form.get("size")
        product_variant.price=request.form.get("price")
        product_variant.sku=request.form.get("sku")
        db.session.commit()
        return redirect(url_for("products.view_product_variants"))
    except Exception as e:
        return(f"error:{e}")

@products_bp.route("/remove_product_variant/<string:p_variants_id>" , methods=["POST"])
def remove_product_variant(p_variants_id):
     try:
    
        product_variant=db.get_or_404(Products_variants, p_variants_id)
        db.session.delete(product_variant)
        db.session.commit()
        return redirect(url_for("products.view_product_variants"))
        
     except Exception as e:
            return(f"error:{e}")

@products_bp.route("/filter_product_variants/<string:price_value>" , methods=["GET"])
def filter_by_price(price_value):
    try:
        filter_price=db.session.execute(db.select(Products_variants).filter(Products_variants.price==price_value)).scalars()
        return render_template("product_variants.html" , filter_price=filter_price)
    
    except Exception as e:
            return(f"error:{e}")
        
@products_bp.route("/filter_product_variants_size/<string:size_value>" , methods=["GET"])
def filter_by_size(size_value):
    try:
        filter_size=db.session.execute(db.select(Products_variants).filter(Products_variants.size==size_value)).scalars()
        return render_template("product_variants.html" , filter_size=filter_size)
    
    except Exception as e:
            return(f"error:{e}")
        

@products_bp.route("/view_product_variants_by_products/<string:product_id>" , methods=["GET"])
def view_product_variants_by_category(product_id):
    try:
        product_variants_by_category=db.session.execute(db.select(Products_variants, Products).join(Products, Products_variants.product_id==Products.id ).filter(Products_variants.product_id==product_id)).scalars()
        return render_template("product_variants.html" , product_variants_by_category=product_variants_by_category)
    
    except Exception as e:
        return(f"error:{e}")
    
    
# -----product_image-----

    
@products_bp.route("/add_product_image", methods=['GET', 'POST'])
def add_product_image():
    try:
        if request.method == "POST":
            raw_url = request.form.get("image_url") or ""
            image_url = raw_url.strip().replace('\\', '/')
            if image_url and not image_url.startswith("http"):
                if not image_url.startswith("/"):
                    image_url = "/" + image_url
            add_product_image = Product_image(
                id=str(uuid.uuid4()),
                p_variants_id=request.form.get("p_variants_id"),
                image_url=image_url,
                is_primary=request.form.get("is_primary") == "True"
            )
            db.session.add(add_product_image)
            db.session.commit()
            return render_template("product_image.html", add_product_image=add_product_image)

        return render_template("add_product_image.html")
    except Exception as e:
        return (f"error:{e}")  

@products_bp.route("/view_product_images" , methods=["GET"])
def view_product_images():
    try:
        product_images=db.session.execute(db.select(Product_image)).scalars()
        return render_template("product_images.html",  product_images=product_images)
    
    except Exception as e:
        return (f"error:{e}")
    
@products_bp.route("/view_product_image/<string:id>", methods=['GET']) 
def view_product_image(id):
    try:
        product_image=db.get_or_404(Product_image, id)
        return render_template("product_variant.html", product_image=product_image)
    except Exception as e:
        return(f"error:{e}")
    

@products_bp.route("/update_product_image/<string:id>" , methods=["POST"])
def update_product_image(id):
    try:
        product_image=db.get_or_404(Product_image,id)
        product_image.image_url=request.form.get("image_url")
        product_image.is_primary=request.form.get("is_primary")
        db.session.commit()
        return redirect(url_for("products.view_product_images"))
    except Exception as e:
        return(f"error:{e}")


@products_bp.route("/remove_product_image/<string:id>", methods=['POST']) 
def remove_product_image(id):
    try:
        remove_image=db.get_or_404(Product_image, id)
        db.session.delete(remove_image)
        db.session.commit()
        return redirect(url_for("products.view_product_images"))
    except Exception as e:
        return(f"error:{e}")



@products_bp.route("/view__image_by_products_variants/<string:p_variants_id>" , methods=["GET"])
def view__image_by_products_variants(p_variants_id):
    try:
        product_image=db.session.execute(db.select(Product_image, Products_variants).join(Products_variants, Product_image.p_variants_id==Products_variants.p_variants_id ).filter(Product_image.p_variants_id==p_variants_id)).scalars()
        return render_template("product_image.html" , product_image=product_image)
    
    except Exception as e:
        return(f"error:{e}")


@products_bp.route("/admin_manage_images", methods=['GET', 'POST'])
def admin_manage_images():
    try:
        if request.method == "POST":
            image_id = request.form.get("image_id")
            new_url = request.form.get("new_url", "").strip()
            if image_id and new_url:
                img = db.get_or_404(Product_image, image_id)
                img.image_url = new_url
                db.session.commit()
                flash(f"Image URL updated to: {new_url}", "success")
                return redirect(url_for("products.admin_manage_images"))
        
        images = db.session.execute(db.select(Product_image)).scalars().all()
        return render_template("admin_manage_images.html", images=images)
    except Exception as e:
        return (f"error:{e}")


# ----product_inventory----


    
@products_bp.route("/add_product_inventory" , methods=['POST','GET'])
def add_product_inventory():
    try:
        if request.method == "POST":
            product_inventory = Product_inventory(
                id=str(uuid.uuid4()),
                p_variants_id=request.form.get("p_variants_id"),
                stock_quantity=request.form.get("stock_quantity"),
            )
            db.session.add(product_inventory)
            db.session.commit()
            return render_template("product_inventory.html", product_inventory=product_inventory)

        return render_template("add_product_inventory.html")
    except Exception as e:
        return (f"error:{e}") 

@products_bp.route("/view_product_inventories" , methods=["GET"])
def view_product_inventories():
    try:
        product_inventories = db.session.execute(db.select(Product_inventory)).scalars()
        return render_template("product_inventories.html", product_inventories=product_inventories)
    except Exception as e:
        return (f"error:{e}") 


    
@products_bp.route("/view_product_inventory/<string:id>", methods=['GET']) 
def view_product_inventory(id):
    try:
        product_inventory=db.get_or_404(Product_inventory, id)
        return render_template("product_inventory.html", product_inventory=product_inventory)
    except Exception as e:
        return(f"error:{e}")
    

@products_bp.route("/update_product_inventory/<string:id>" , methods=["POST"])
def update_product_inventory(id):
    try:
        product_inventory=db.get_or_404(Product_inventory,id)
        product_inventory.stock_quantity=request.form.get("stock_quantity")
        db.session.commit()
        return redirect(url_for("products.view_product_inventory", id=id))
    except Exception as e:
        return(f"error:{e}")   


@products_bp.route("/remove_product_inventory/<string:id>", methods=['POST']) 
def remove_product_inventory(id):
    try:
        remove_product=db.get_or_404(Product_inventory, id)
        db.session.delete(remove_product)
        db.session.commit()
        return redirect(url_for("products.view_product_inventory" , id=id))
    except Exception as e:
        return(f"error:{e}")
    
@products_bp.route("/filter_product_inventory_by_stock/<int:stock_value>", methods=['GET'])
def filter_by_stock(stock_value):
    inventory_by_stock=db.session.execute(db.select(Product_inventory).filter(Product_inventory.stock_quantity >= stock_value)).scalars().all()
    return render_template("product_inventories.html" , product_inventories=inventory_by_stock)

 
@products_bp.route("/view_products_inventory_by_pro_variants/<string:p_variants_id>" , methods=["GET"])
def view_products_inventory_by_pro_variants(p_variants_id):
    try:
        product_inventory=db.session.execute(db.select(Product_inventory, Products_variants).join(Products_variants, Product_inventory.p_variants_id ==Products_variants.p_variants_id ).filter(Product_inventory.p_variants_id==p_variants_id)).scalars()
        return render_template("product_inventory.html" , product_inventory=product_inventory)
    
    except Exception as e:
        return(f"error:{e}")  


