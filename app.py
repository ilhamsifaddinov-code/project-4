from flask import Flask, render_template, request, jsonify
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)

# Baza menen islesiw
def get_db_connection():
    conn = sqlite3.connect('magazin.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    # Ónimler tablicası
    c.execute('''CREATE TABLE IF NOT EXISTS products 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, description TEXT, price REAL, image TEXT, category TEXT, sizes TEXT, colors TEXT)''')
    # Buyırtpalar tablicası
    c.execute('''CREATE TABLE IF NOT EXISTS orders 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, items TEXT, total REAL, customer_name TEXT, phone TEXT, address TEXT, payment_method TEXT, status TEXT, date TEXT)''')
    
    # Eger baza bos bolsa, baslanǵısh ónimlerdi qosıw
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        products = [
            ('Qara klassik kostyum', 'Erkekler hám hayallar ushın klassik qara kostyum. Minimalistik usıl.', 150.0, 'https://images.unsplash.com/photo-1594938298596-1c251433b91a?w=600', 'Kostyumlar', 'S,M,L,XL', 'Qara'),
            ('Aq paxta futbolka', '100% organikalıq paxtadan islengen aq futbolka.', 35.0, 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600', 'Futbolkalar', 'S,M,L', 'Aq,Qara'),
            ('Kojalıq qara kurtka', 'Haqıyqıy kojadan islengen stil kurtka.', 250.0, 'https://images.unsplash.com/photo-1520975954732-38dd512914fc?w=600', 'Kurtkalar', 'M,L', 'Qara')
        ]
        c.executemany("INSERT INTO products (name, description, price, image, category, sizes, colors) VALUES (?, ?, ?, ?, ?, ?, ?)", products)
    conn.commit()
    conn.close()

init_db()

# Marshrutlar (HTML betler)
@app.route('/')
def index():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return render_template('index.html', products=products)

@app.route('/product/<int:product_id>')
def product(product_id):
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    conn.close()
    return render_template('product.html', p=product)

@app.route('/cart')
def cart():
    return render_template('cart.html')

@app.route('/checkout')
def checkout():
    return render_template('checkout.html')

@app.route('/admin')
def admin():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products').fetchall()
    orders = conn.execute('SELECT * FROM orders ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('admin.html', products=products, orders=orders)

# API: Buyırtpa rásmiylestiriw (Simulyaciya)
@app.route('/api/checkout', methods=['POST'])
def api_checkout():
    data = request.json
    conn = get_db_connection()
    c = conn.cursor()
    
    # Tólew simulyaciyası (Click/Payme/Stripe)
    payment_method = data.get('payment_method')
    status = f"Tólendi ({payment_method})"
    
    c.execute("INSERT INTO orders (items, total, customer_name, phone, address, payment_method, status, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (json.dumps(data['items']), data['total'], data['name'], data['phone'], data['address'], payment_method, status, datetime.now().strftime("%Y-%m-%d %H:%M")))
    order_id = c.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "order_id": order_id})

if __name__ == '__main__':
    app.run(debug=True)