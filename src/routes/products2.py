from flask import Blueprint , redirect , url_for , session , request , json , jsonify , flash 
from collections import defaultdict
from src.models import Products 
from src.config import db
import uuid
from src.models import Categories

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

products2_bp=Blueprint('products2' , __name__)

@products2_bp.route("/api/add_products" , methods=['POST' , 'GET'])
def api_add_products():
    if not session.get("is_admin" , False):
        flash("Access Denied. Admin Only" , "Error" )
        return redirect(url_for("categories.home"))
    try:
        if request.method=='POST':
            # print("=== DEBUG ===")
            # print("request.form:", request.form)
            # # print("request.json:", request.json)
            # print("request.data:", request.data)
            # print("=============")
           
            data = request.form if request.form else {}
            product=Products(
               id=str(uuid.uuid4()),
              
               product_name = data.get("product_name"),
               category_id=data.get("category_id"),
               
               product_description=data.get("product_description"),
               core_instructions=data.get("core_instructions"),
               gender=data.get("gender")
               
            )
            db.session.add(product)
            db.session.commit()
            return jsonify({"Message":"products added successfully" , "product":{
             "id":product.id,
             "product_name":product.product_name,
             "category_id":product.category_id,
             "product_description":product.product_description,
             "core_instructions":product.core_instructions,
             "gender":product.gender} })
        categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(categories)
        return jsonify({"categories":[
            {"id":cat[0], "name":cat[1]}
            for cat in ordered_categories
        ]
            
        })
        
    except Exception as e:
        return (f"error:{e}")


@products2_bp.route("/api/view_products" , methods=['GET'])
def api_get_all_products():
    try:
        products=db.session.execute(db.select(Products)).scalars().all()
        categories=db.session.execute(db.select(Categories)).scalars().all()
        ordered_categories = build_category_tree(categories)
        category_map = {category.id: category.name for category in categories}
    
        
        return jsonify({'Message':"get all products successfuly" , "product":[
            {
             "id":product.id,
             "product_name":product.product_name,
             "category_id":product.category_id,
             "product_description":product.product_description,
             "core_instructions":product.core_instructions,
             "gender":product.gender}
             for product in products
            ]
            #             "categories":[
            #     {
            #      "id":category.id,
            #      "name":category.name,
            #      "slug":category.slug,
            #      "parent_id":category.parent_id
            #      } for category in categories
                
            #     ], 
            # "ordered_categories":ordered_categories ,"category_map":category_map,
            })
        
    except Exception as e:
        return (f"error:{e}")


