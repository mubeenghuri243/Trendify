from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from src.config import db
from src.models import Categories, Products, Products_variants, Product_image, Product_inventory, Orders, Users
import uuid

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def build_category_tree(categories, as_objects=False):
    children_map = {}
    for category in categories:
        children_map.setdefault(category.parent_id, []).append(category)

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


def normalize_slug(raw_text):
    if not raw_text:
        return ''
    text = raw_text.strip().lower()
    return ''.join(ch if ch.isalnum() or ch == ' ' else '-' for ch in text).replace(' ', '-')


def normalize_image_url(raw_url):
    if not raw_url:
        return raw_url
    normalized = raw_url.strip().replace('\\', '/')
    if normalized.startswith('http://') or normalized.startswith('https://') or normalized.startswith('//'):
        return normalized
    if not normalized.startswith('/'):
        normalized = '/' + normalized
    return normalized


@admin_bp.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('is_admin', False):
        flash('Access denied. Admin only.', 'error')
        return redirect(url_for('users.login'))

    categories = db.session.execute(db.select(Categories)).scalars().all()
    products = db.session.execute(db.select(Products)).scalars().all()
    orders = db.session.execute(db.select(Orders)).scalars().all()
    users = db.session.execute(db.select(Users)).scalars().all()

    ordered_categories = build_category_tree(categories)
    category_map = {category.id: category.name for category in categories}
    category_parent_map = {category.id: category.name for category in categories}
    category_counts = {category.id: 0 for category in categories}

    product_cards = []
    for product in products:
        variants = list(product.products_variants)
        first_variant = variants[0] if variants else None
        featured_price = f"${first_variant.price:.2f}" if first_variant else 'N/A'
        image_url = None
        if first_variant and first_variant.product_images:
            image_url = first_variant.product_images[0].image_url
        category_counts[product.category_id] = category_counts.get(product.category_id, 0) + 1
        product_cards.append({
            'id': product.id,
            'name': product.product_name,
            'category_name': category_map.get(product.category_id, 'Unknown'),
            'gender': product.gender,
            'variant_count': len(variants),
            'featured_price': featured_price,
            'image_url': normalize_image_url(image_url) if image_url else None,
        })

    if request.method == 'POST':
        form_type = request.form.get('form_type')

        if form_type == 'add_category':
            category_name = request.form.get('category_name', '').strip()
            slug = request.form.get('category_slug', '').strip() or normalize_slug(category_name)
            parent_id = request.form.get('parent_id') or None

            if not category_name or not slug:
                flash('Category name and slug are required.', 'error')
                return redirect(url_for('admin.dashboard') + '#categories')

            try:
                new_category = Categories(
                    id=str(uuid.uuid4()),
                    name=category_name,
                    slug=slug,
                    parent_id=parent_id
                )
                db.session.add(new_category)
                db.session.commit()
                flash('Category added successfully.', 'success')
            except Exception as exc:
                db.session.rollback()
                flash(f'Unable to add category: {exc}', 'error')
            return redirect(url_for('admin.dashboard') + '#categories')

        if form_type == 'add_product':
            product_name = request.form.get('product_name', '').strip()
            category_id = request.form.get('product_category_id')
            product_description = request.form.get('product_description', '').strip()
            core_instructions = request.form.get('core_instructions', '').strip()
            gender = request.form.get('gender')

            variant_color = request.form.get('variant_color', '').strip()
            variant_size = request.form.get('variant_size', '').strip()
            price = request.form.get('variant_price', '').strip()
            sku = request.form.get('variant_sku', '').strip() or f"SKU-{uuid.uuid4().hex[:8].upper()}"
            stock_quantity = request.form.get('stock_quantity', '').strip()

            image_url = request.form.get('image_url', '').strip()
            is_primary = request.form.get('is_primary') == 'True'

            if not product_name or not category_id or not product_description or not core_instructions or not gender:
                flash('Please fill all product details.', 'error')
                return redirect(url_for('admin.dashboard') + '#products')

            if not variant_color or not variant_size or not price or not stock_quantity:
                flash('Please fill all variant details.', 'error')
                return redirect(url_for('admin.dashboard') + '#products')

            if not image_url:
                flash('Please provide a product image URL.', 'error')
                return redirect(url_for('admin.dashboard') + '#products')

            try:
                product = Products(
                    id=str(uuid.uuid4()),
                    product_name=product_name,
                    category_id=category_id,
                    product_description=product_description,
                    core_instructions=core_instructions,
                    gender=gender
                )
                db.session.add(product)

                variant = Products_variants(
                    p_variants_id=str(uuid.uuid4()),
                    product_id=product.id,
                    color=variant_color,
                    size=variant_size,
                    price=float(price),
                    sku=sku
                )
                db.session.add(variant)

                inventory = Product_inventory(
                    id=str(uuid.uuid4()),
                    p_variants_id=variant.p_variants_id,
                    stock_quantity=int(stock_quantity)
                )
                db.session.add(inventory)

                product_image = Product_image(
                    id=str(uuid.uuid4()),
                    p_variants_id=variant.p_variants_id,
                    image_url=normalize_image_url(image_url),
                    is_primary=is_primary
                )
                db.session.add(product_image)

                db.session.commit()
                flash('Product created successfully with its variant, inventory, and image.', 'success')
            except Exception as exc:
                db.session.rollback()
                flash(f'Unable to create product: {exc}', 'error')
            return redirect(url_for('admin.dashboard') + '#products')

    return render_template(
        'admin_dashboard.html',
        categories=categories,
        ordered_categories=ordered_categories,
        category_counts=category_counts,
        category_parent_map=category_parent_map,
        total_users=len(users),
        is_admin=session.get('is_admin', False),
        current_user_id=session.get('id')
    )
