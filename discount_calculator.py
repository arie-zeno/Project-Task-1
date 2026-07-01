from flask import Flask, render_template_string, request

app = Flask(__name__)

def format_idr(value):
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

app.jinja_env.filters["idr"] = format_idr

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Discount Calculator</title>
    <style>
        body { font-family: system-ui, sans-serif; max-width: 500px; margin: 40px auto; padding: 20px; }
        input { width: 100%; padding: 8px; margin: 6px 0 16px; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background: #2563eb; color: #fff; border: none; border-radius: 6px; cursor: pointer; }
        button:hover { background: #1d4ed8; }
        .result { margin-top: 20px; padding: 16px; background: #f0fdf4; border-radius: 6px; }
        .error { background: #fef2f2; color: #dc2626; }
        label { font-weight: 600; }
    </style>
</head>
<body>
    <h2>Discount Calculator</h2>
    <form method="post">
        <label for="price">Price per unit (Rp)</label>
        <input type="number" step="0.01" min="0" name="price" id="price" value="{{ price }}" required>

        <label for="discount">Discount rate (%)</label>
        <input type="number" step="0.01" min="0" max="100" name="discount" id="discount" value="{{ discount }}" required>

        <label for="quantity">Quantity</label>
        <input type="number" step="1" min="1" name="quantity" id="quantity" value="{{ quantity }}" required>

        <button type="submit">Calculate</button>
    </form>

    {% if result is not none %}
    <div class="result">
        <h3>Order Summary</h3>
        <p>Price per unit: <strong>Rp. {{ price|idr }}</strong></p>
        <p>Quantity: <strong>{{ quantity }}</strong></p>
        <p>Discount rate: <strong>{{ discount }}%</strong></p>
        <p>Subtotal: <strong>Rp. {{ subtotal|idr }}</strong></p>
        <p>Discount amount: <strong>-Rp. {{ discount_amount|idr }}</strong></p>
        <hr>
        <p style="font-size: 1.2em;">Total after discount: <strong>Rp. {{ result|idr }}</strong></p>
    </div>
    {% endif %}

    {% if error %}
    <div class="result error">{{ error }}</div>
    {% endif %}
</body>
</html>
"""

def calculate(price, discount_rate, quantity):
    subtotal = price * quantity
    discount_amount = subtotal * (discount_rate / 100)
    total = subtotal - discount_amount
    return subtotal, discount_amount, total

@app.route("/", methods=["GET", "POST"])
def index():
    price = discount = quantity = ""
    result = None
    subtotal = discount_amount = None
    error = None

    if request.method == "POST":
        try:
            price = float(request.form["price"])
            discount = float(request.form["discount"])
            quantity = int(request.form["quantity"])

            if price < 0 or discount < 0 or discount > 100 or quantity < 1:
                raise ValueError("Invalid input range")

            subtotal, discount_amount, result = calculate(price, discount, quantity)
        except (ValueError, KeyError):
            error = "Please enter valid numbers (price ≥ 0, discount 0–100, quantity ≥ 1)."

    return render_template_string(
        HTML,
        price=price,
        discount=discount,
        quantity=quantity,
        result=result,
        subtotal=subtotal,
        discount_amount=discount_amount,
        error=error,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
