from src.config import create_app
app = create_app()
app.app_context().push()
from src.models import Categories
cat = Categories.query.first()
print(cat.id if cat else 'No categories')