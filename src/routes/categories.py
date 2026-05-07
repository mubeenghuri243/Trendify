from collections import defaultdict
from flask import Blueprint, render_template , redirect , url_for , session , request, json , jsonify , flash
from src.config import db
import uuid
from src.models import Categories , Products, Products_variants 
from sqlalchemy.orm import joinedload, selectinload
categories_bp=Blueprint('categories' , __name__)


def build_category_tree(categories, as_objects=False):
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
            if as_objects:
                ordered.append((category, prefix))
            else:
                ordered.append((category.id, f"{prefix}{category.name}"))
            add_children(category.id, level + 1)

    add_children(None, 0)
    return ordered


def get_descendant_category_ids(categories, parent_id):
    children_map = defaultdict(list)
    for category in categories:
        children_map[category.parent_id].append(category.id)

    all_ids = [parent_id]

    def collect_ids(current_id):
        for child_id in children_map.get(current_id, []):
            all_ids.append(child_id)
            collect_ids(child_id)

    collect_ids(parent_id)
    return all_ids


@categories_bp.route("/home")
def home():
    try:
        categories=db.session.execute(db.select(Categories)).scalars().all()
        # products=db.session.execute(db.select(Products)).scalars().all()
        # print("Products:", products)
        return render_template("home.html" , categories=categories , products=None, selected_category=None,  is_filtered=False)
    
    except Exception as e:
        return (f"error:{e}")
    

@categories_bp.route("/add_categories" , methods=['GET' , 'POST'])
def add_categories():
    try:
        if request.method=='POST':
           parent_id=request.form.get("parent_id")
           if parent_id =="":
               parent_id=None
               
        
           categories=Categories(
               id=str(uuid.uuid4()),
               name=request.form.get("name"),
               slug=request.form.get("slug"),
               parent_id=parent_id
               
           )
           db.session.add(categories)
           db.session.commit()
           return redirect(url_for("categories.view_categories"))
        get_categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(get_categories, as_objects=False)
        return render_template("add_category.html" , categories=ordered_categories)
    
    except Exception as e:
        return (f"error:{e}")
   
@categories_bp.route("/view_categories" , methods=['GET'])
def view_categories():
    try:
        categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(categories, as_objects=True)
        return render_template("show_categories.html" , categories=categories, ordered_categories=ordered_categories)
        
    except Exception as e:
        return (f"error:{e}")

@categories_bp.route("/view_category/<string:id>" , methods=['GET'])
def view_category(id):
    try:
        selected_category = db.get_or_404(Categories, id)
        all_categories = db.session.execute(db.select(Categories)).scalars().all()
        children = db.session.execute(db.select(Categories).filter(Categories.parent_id==id)).scalars().all()
        all_ids = get_descendant_category_ids(all_categories, id)
        
        products=db.session.execute(
            db.select(Products)
            .filter(Products.category_id.in_(all_ids))
            .options(
                selectinload(Products.products_variants).selectinload(Products_variants.product_images)
            )
        ).scalars().all()
        
        print(f"Categor_product:{products} id:{id}")
        return render_template("home.html" , categories=all_categories, children=children, selected_category=selected_category, products=products ,is_filtered=True)
            
    except Exception as e:
        return(f"error:{e}")

    
@categories_bp.route("/update_category/<string:id>" , methods=['POST'])
def update_category(id):
    try:
        category=db.get_or_404(Categories, id)
        category.name=request.form.get("name")
        category.parent_id=request.form.get("parent_id")
        category.slug=request.form.get("slug")
        db.session.commit()
        return redirect(url_for("categories.view_categories"))
    except Exception as e:
        return (f"error{e}")


        
@categories_bp.route("/remove_category/<string:id>" , methods=['DELETE'])
def remove_category(id):  
    try:
        single_category=db.get_or_404(Categories, id)
        db.session.delete(single_category)
        db.session.commit()
        return redirect(url_for("categories.view_categories"))
    except Exception as e:
        return (f"error:{e}")
    

    