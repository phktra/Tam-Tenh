  // Global add-to-cart helper
  async function addToCart(product) {
    const res = await fetch('/cart/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(product)
    });
    const data = await res.json();
    if (data.success) {
      document.getElementById('cart-count-badge').textContent = data.cart_count;
      const toast = new bootstrap.Toast(document.getElementById('cartToast'));
      document.getElementById('toastMessage').innerHTML =
        '<i class="bi bi-check-circle-fill me-2 text-success"></i> <strong>' + product.title.substring(0, 30) + '...</strong> added to cart!';
      toast.show();
    }
  }
