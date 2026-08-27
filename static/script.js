// LocalStorage arqalı korzinanı basqarıw
let cart = JSON.parse(localStorage.getItem('cart')) || [];

function updateCartCount() {
    const countEl = document.getElementById('cart-count');
    if (countEl) {
        countEl.innerText = cart.reduce((sum, item) => sum + item.quantity, 0);
    }
}

function addToCart(id, name, price, image) {
    const size = document.getElementById('size').value;
    const color = document.getElementById('color').value;
    
    let existingItem = cart.find(item => item.id === id && item.size === size && item.color === color);
    
    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push({ id, name, price, image, size, color, quantity: 1 });
    }
    
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    alert('Ónim korzinaǵa qosıldı!');
}

function renderCart() {
    const cartItems = document.getElementById('cart-items');
    const cartTotal = document.getElementById('cart-total');
    if (!cartItems) return;

    cartItems.innerHTML = '';
    let total = 0;

    if (cart.length === 0) {
        cartItems.innerHTML = '<tr><td colspan="5">Korzinańız bos.</td></tr>';
        cartTotal.innerText = '0';
        return;
    }

    cart.forEach((item, index) => {
        total += item.price * item.quantity;
        cartItems.innerHTML += `
            <tr>
                <td><img src="${item.image}" width="50" style="object-fit:cover;"></td>
                <td>${item.name} (${item.color}, ${item.size})</td>
                <td>$${item.price}</td>
                <td>${item.quantity}</td>
                <td><button onclick="removeFromCart(${index})" style="background:none; border:none; text-decoration:underline; cursor:pointer;">Óshiriw</button></td>
            </tr>
        `;
    });
    cartTotal.innerText = total;
}

function removeFromCart(index) {
    cart.splice(index, 1);
    localStorage.setItem('cart', JSON.stringify(cart));
    renderCart();
    updateCartCount();
}

async function submitOrder(event) {
    event.preventDefault();
    if (cart.length === 0) {
        alert("Korzinańız bos!");
        return;
    }

    const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const orderData = {
        name: document.getElementById('name').value,
        phone: document.getElementById('phone').value,
        address: document.getElementById('address').value,
        payment_method: document.getElementById('payment').value,
        items: cart,
        total: total
    };

    const btn = document.getElementById('checkout-btn');
    btn.innerText = "Kútiń...";
    btn.disabled = true;

    try {
        const response = await fetch('/api/checkout', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(orderData)
        });
        const result = await response.json();
        
        if (result.success) {
            alert('Buyırtpańız qabıl etildi! Buyırtpa ID: #' + result.order_id);
            localStorage.removeItem('cart');
            window.location.href = '/';
        }
    } catch (error) {
        alert("Qátelik júz berdi!");
        btn.innerText = "Tólemdi tastıyıqlaw";
        btn.disabled = false;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();
    renderCart();
});