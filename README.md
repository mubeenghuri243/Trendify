# Trendify - E-commerce Web Application

## 📋 Project Description

Trendify is a comprehensive e-commerce web application built with Flask, designed to provide a seamless online shopping experience. The platform features a robust product catalog, user authentication, shopping cart functionality, secure payment processing, and an integrated AI-powered chatbot for enhanced customer interaction. This project demonstrates modern web development practices with a focus on scalability, security, and user experience.

## ✨ Features

- **User Management**: Complete user registration, authentication, and profile management
- **Product Catalog**: Hierarchical category system with detailed product listings, variants, and inventory tracking
- **Shopping Cart**: Persistent cart functionality with quantity management
- **Order Management**: Full order lifecycle from placement to fulfillment
- **Payment Integration**: Secure payment processing via Stripe
- **Admin Panel**: Comprehensive admin interface for product and category management
- **AI Chatbot**: Groq-powered conversational assistant for customer support
- **Review System**: Customer reviews and ratings for products
- **Wishlist**: Save favorite products for later
- **Coupon System**: Discount codes and promotional offers
- **Responsive Design**: Mobile-friendly web interface
- **MCP Server Integration**: Model Context Protocol server for external integrations

## 🛠 Tech Stack

### Backend
- **Python 3.x**
- **Flask** - Web framework
- **SQLAlchemy** - ORM for database operations
- **Flask-Migrate** - Database migrations
- **Flask-SQLAlchemy** - Flask integration for SQLAlchemy

### Frontend
- **HTML5/CSS3** - Markup and styling
- **Jinja2** - Template engine
- **JavaScript** - Client-side interactions

### Database
- **MySQL** (via PyMySQL driver)
- **Alembic** - Database migration tool

### External Services
- **Stripe** - Payment processing
- **Groq** - AI chatbot functionality
- **FastMCP** - Model Context Protocol server

### Development Tools
- **python-dotenv** - Environment variable management
- **httpx** - HTTP client for API calls
- **Pydantic** - Data validation

## 📁 Project Structure

```
trendify-ecommerce/
├── app.py                          # Main Flask application entry point
├── my_server.py                   # MCP Server implementation
├── requirements.txt                # Python dependencies
├── temp_query.py                   # Temporary query file
├── migrations/                     # Database migrations
│   ├── alembic.ini
│   ├── env.py
│   ├── README
│   ├── script.py.mako
│   └── versions/                   # Migration scripts
├── src/
│   ├── config.py                  # Flask app configuration
│   ├── models.py                  # SQLAlchemy database models
│   └── routes/                    # Flask blueprints
│       ├── address.py             # Address management
│       ├── cart.py                # Shopping cart functionality
│       ├── categories.py          # Product categories
│       ├── chatbot.py             # AI chatbot integration
│       ├── checkout.py            # Checkout process
│       ├── orders.py              # Order management
│       ├── payments.py            # Payment processing
│       ├── products.py            # Product management (web)
│       ├── products2.py           # Product management (API)
│       └── users.py               # User authentication
├── static/                        # Static assets
│   ├── style.css                  # Main stylesheet
│   └── products/                  # Product images
└── templates/                     # Jinja2 templates
    ├── _chatbot_widget.html       # Chatbot widget
    ├── add_admin.html             # Admin creation
    ├── add_category.html          # Category management
    ├── add_product_image.html     # Product image upload
    ├── add_product_inventory.html # Inventory management
    ├── add_products.html          # Product creation
    ├── address.html               # Address forms
    ├── admin_manage_images.html   # Image management
    ├── cart_items.html            # Cart items display
    ├── cart.html                  # Shopping cart
    ├── chatbot.html               # Chatbot interface
    ├── checkout.html              # Checkout page
    ├── home.html                  # Homepage
    ├── login.html                 # User login
    ├── order.html                 # Order details
    ├── payment_cancel.html        # Payment cancellation
    ├── payment_success.html       # Payment success
    ├── payments.html              # Payment forms
    ├── product_image.html         # Image display
    ├── product_images.html        # Image gallery
    ├── product_inventories.html   # Inventory display
    ├── product_inventory.html     # Inventory forms
    ├── product_success.html       # Success messages
    ├── product_variant.html       # Product variants
    ├── product_variants.html      # Variant management
    ├── product.html               # Product details
    ├── profile_detail.html        # User profile
    ├── show_categories.html       # Category listing
    ├── show_products.html         # Product listing
    └── ...
```

## 🚀 How to Run Locally

### Prerequisites
- Python 3.8 or higher
- MySQL database
- Git

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd trendify-ecommerce
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=mysql+pymysql://username:password@localhost/trendify_db
   STRIPE_SECRET_KEY=your-stripe-secret-key
   STRIPE_PUBLIC_KEY=your-stripe-public-key
   GROQ_API_KEY=your-groq-api-key
   ```

6. **Initialize database**
   ```bash
   flask db upgrade
   ```

7. **Run the application**
   ```bash
   python app.py
   ```

8. **Access the application**
   
   Open your browser and navigate to `http://127.0.0.1:5000`

### Running the MCP Server

To run the MCP server for external integrations:

```bash
python my_server.py
```

## 📡 API Endpoints

### Products API

- **GET /api/view_products**
  - Retrieve all products
  - Response: JSON array of product objects

- **POST /api/add_products**
  - Add a new product (Admin only)
  - Body: Form data with product details
  - Response: Success/error message

## 🔧 MCP Server Details

Trendify includes a Model Context Protocol (MCP) server built with FastMCP, enabling seamless integration with external AI assistants and automation tools.

### MCP Tools

- **get_all_products**: Retrieves all products from the Trendify store
  - Returns: JSON data of all products
  - Usage: Access product catalog programmatically

### MCP Resources

- **products://all**: Resource endpoint for accessing all product data
  - Format: JSON
  - Provides: Complete product information

### MCP Prompts

- **summarize_products**: AI prompt for generating product summaries
  - Generates prompts for analyzing product data
  - Useful for automated reporting and insights

### Running MCP Server

```bash
python my_server.py
```

The MCP server runs on streamable HTTP transport and integrates with the main Flask application running on `http://127.0.0.1:5000`.

## 📸 Screenshots

*Coming soon - Screenshots will be added to showcase the application's user interface and key features.*

## 👤 Author

**Mobeen Ramzan**

- LinkedIn: (https://linkedin.com/in/mobeen-ramzan)
- Email: [mubeenghuri243@gmail.com]
- GitHub: (https://github.com/mubeenghuri243)
---

*Built with ❤️ using Flask, Groq AI, Stripe & FastMCP*</content>
<parameter name="filePath">d:\Trendify – E-commerce Web Application\README.md