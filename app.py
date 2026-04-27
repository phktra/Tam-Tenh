from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import requests

app = Flask(__name__)
app.secret_key = "fakestore-secret-key"

FAKESTORE_API = "https://fakestoreapi.com"


def get_cart_item_types_count(cart):
    return len(cart)


def get_categories():
    try:
        res = requests.get(f"{FAKESTORE_API}/products/categories", timeout=5)
        return res.json()
    except:
        return []


def get_products(category=None, limit=20):
    try:
        if category:
            res = requests.get(f"{FAKESTORE_API}/products/category/{category}", timeout=5)
        else:
            res = requests.get(f"{FAKESTORE_API}/products?limit={limit}", timeout=5)
        return res.json()
    except:
        return []


def get_product(product_id):
    try:
        res = requests.get(f"{FAKESTORE_API}/products/{product_id}", timeout=5)
        return res.json()
    except:
        return None


@app.route("/")
def index():
    category = request.args.get("category", "")
    products = get_products(category if category else None)
    categories = get_categories()
    cart_count = get_cart_item_types_count(session.get("cart", {}))
    return render_template("index.html", products=products, categories=categories,
                           selected_category=category, cart_count=cart_count)


@app.route("/products")
def products():
    category = request.args.get("category", "")
    products = get_products(category if category else None, limit=100)
    categories = get_categories()
    cart_count = get_cart_item_types_count(session.get("cart", {}))
    return render_template("products.html", products=products, categories=categories,
                           selected_category=category, cart_count=cart_count)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product(product_id)
    if not product:
        return redirect(url_for("index"))
    categories = get_categories()
    cart_count = get_cart_item_types_count(session.get("cart", {}))
    # Get related products (same category)
    related = [p for p in get_products(product.get("category")) if p["id"] != product_id][:4]
    return render_template("product_detail.html", product=product, categories=categories,
                           related=related, cart_count=cart_count)


@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    categories = get_categories()
    total = sum(item["price"] * item["quantity"] for item in cart.values())
    cart_count = get_cart_item_types_count(cart)
    return render_template("cart.html", cart=cart, categories=categories,
                           total=total, cart_count=cart_count)


@app.route("/checkout")
def checkout():
    cart = session.get("cart", {})
    categories = get_categories()
    total = sum(item["price"] * item["quantity"] for item in cart.values())
    cart_count = get_cart_item_types_count(cart)
    return render_template("checkout.html", cart=cart, categories=categories,
                           total=total, cart_count=cart_count)


@app.route("/cart/add", methods=["POST"])
def add_to_cart():
    data = request.get_json()
    product_id = str(data.get("id"))
    cart = session.get("cart", {})

    if product_id in cart:
        cart[product_id]["quantity"] += 1
    else:
        cart[product_id] = {
            "id": data["id"],
            "title": data["title"],
            "price": data["price"],
            "image": data["image"],
            "quantity": 1,
        }

    session["cart"] = cart
    cart_count = get_cart_item_types_count(cart)
    return jsonify({"success": True, "cart_count": cart_count})


@app.route("/cart/update", methods=["POST"])
def update_cart():
    data = request.get_json()
    product_id = str(data.get("id"))
    quantity = int(data.get("quantity", 0))
    cart = session.get("cart", {})

    if quantity <= 0:
        cart.pop(product_id, None)
    elif product_id in cart:
        cart[product_id]["quantity"] = quantity

    session["cart"] = cart
    cart_count = get_cart_item_types_count(cart)
    total = sum(item["price"] * item["quantity"] for item in cart.values())
    return jsonify({"success": True, "cart_count": cart_count, "total": round(total, 2)})


@app.route("/cart/remove", methods=["POST"])
def remove_from_cart():
    data = request.get_json()
    product_id = str(data.get("id"))
    cart = session.get("cart", {})
    cart.pop(product_id, None)
    session["cart"] = cart
    cart_count = get_cart_item_types_count(cart)
    total = sum(item["price"] * item["quantity"] for item in cart.values())
    return jsonify({"success": True, "cart_count": cart_count, "total": round(total, 2)})


@app.route("/order/place", methods=["POST"])
def place_order():
    session["cart"] = {}
    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(debug=True)
