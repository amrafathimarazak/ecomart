import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import api from '../services/api';

export default function Cart() {
  const navigate = useNavigate();
  const { cartItems, removeFromCart, updateQuantity, cartTotal } = useCart();
  const [wishlist, setWishlist] = useState([]);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const fetchUserAndWishlist = async () => {
      const storedUser = localStorage.getItem('user');
      if (storedUser) {
        const parsedUser = JSON.parse(storedUser);
        setUser(parsedUser);
        if (parsedUser.type === 'customer' && parsedUser.details && parsedUser.details.customer_id) {
          try {
            const response = await api.get(`/api/wishlist?customer_id=${parsedUser.details.customer_id}`);
            setWishlist(response.data.map(item => item.item_id));
          } catch (error) {
            console.error('Error fetching wishlist:', error);
          }
        }
      }
    };
    fetchUserAndWishlist();
  }, []);

  const handleWishlistToggle = async (e, productId) => {
    e.preventDefault();
    if (!user || user.type !== 'customer') {
      alert('Please login as a customer to add items to wishlist.');
      return;
    }

    try {
      const response = await api.post('/api/wishlist/toggle', {
        customer_id: user.details.customer_id,
        item_id: productId
      });

      if (response.data.status === 'added') {
        setWishlist([...wishlist, productId]);
      } else if (response.data.status === 'removed') {
        setWishlist(wishlist.filter(id => id !== productId));
      }
    } catch (error) {
      console.error('Error toggling wishlist:', error);
    }
  };

  const getProductImage = (product) => {
    if (product.item_image && (product.item_image.startsWith('http') || product.item_image.startsWith('data:'))) return product.item_image;
    if (product.item_image && product.item_image.length > 5) return `http://localhost:5000/static/uploads/products/${product.item_image}`;
    const name = product.item_name ? product.item_name.toLowerCase() : '';
    if (name.includes('haakaa') || (name.includes('baby') && name.includes('brush'))) return "https://images.unsplash.com/photo-1519689680058-324335c77eba?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
    if (name.includes('shampoo') || name.includes('soap') || name.includes('block')) return "https://images.unsplash.com/photo-1600857062241-98e5dba9f214?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
    if (name.includes('brush') || name.includes('bamboo')) return "https://images.unsplash.com/photo-1603960358482-12a146430932?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
    if (name.includes('sponge') || name.includes('cloth') || name.includes('scrubber')) return "https://images.unsplash.com/photo-1596450529514-6b956324d673?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
    if (name.includes('gloves')) return "https://images.unsplash.com/photo-1594498653385-d5172c532c00?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
    return "https://images.unsplash.com/photo-1542601906990-24d4c16c3f6d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80";
  };

  if (cartItems.length === 0) {
    return (
      <div className="container fade-in" style={{ padding: '6rem 2rem', textAlign: 'center', minHeight: '60vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="var(--color-text-muted)" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round" style={{ marginBottom: '1.5rem' }}>
          <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z" />
          <line x1="3" y1="6" x2="21" y2="6" />
          <path d="M16 10a4 4 0 0 1-8 0" />
        </svg>
        <h2 style={{ fontSize: '2rem', marginBottom: '1rem', color: 'var(--color-text-main)' }}>Your Cart is Empty</h2>
        <p style={{ color: 'var(--color-text-muted)', marginBottom: '2rem' }}>Looks like you haven't added anything to your sustainable stash yet.</p>
        <Link to="/products" className="btn btn-primary" style={{ padding: '1rem 2.5rem' }}>Start Shopping</Link>
      </div>
    );
  }

  return (
    <div className="container fade-in" style={{ padding: '6rem 2rem' }}>
      <h1 style={{ fontSize: '2.5rem', marginBottom: '3rem', color: 'var(--color-primary)' }}>Your Cart</h1>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '3rem', alignItems: 'start' }}>
        {/* Cart Items List */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {cartItems.map((item) => (
            <div key={item.item_id} style={{ display: 'flex', gap: '1.5rem', padding: '1.5rem', border: '1px solid #eee', borderRadius: 'var(--radius-md)', backgroundColor: 'white' }}>
              {/* Image */}
              <div style={{ width: '100px', height: '100px', borderRadius: '8px', overflow: 'hidden', flexShrink: 0 }}>
                <img src={getProductImage(item)} alt={item.item_name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
              </div>

              {/* Details */}
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                    <h3 style={{ fontSize: '1.1rem', fontWeight: '600', color: 'var(--color-text-main)' }}>{item.item_name}</h3>
                    <span style={{ fontWeight: 'bold', color: 'var(--color-primary)' }}>₹{item.item_price * item.quantity}</span>
                  </div>
                  <span style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>Unit Price: ₹{item.item_price}</span>
                  {item.item_stock === 0 && (
                    <div style={{ marginTop: '0.5rem' }}>
                      <span style={{ fontSize: '0.8rem', color: '#ef4444', fontWeight: 'bold', padding: '4px 8px', background: '#fee2e2', borderRadius: '4px' }}>Out of Stock</span>
                    </div>
                  )}
                  {item.item_stock > 0 && item.quantity > item.item_stock && (
                    <div style={{ marginTop: '0.5rem' }}>
                      <span style={{ fontSize: '0.8rem', color: '#f59e0b', fontWeight: 'bold', padding: '4px 8px', background: '#fef3c7', borderRadius: '4px' }}>Only {item.item_stock} left</span>
                    </div>
                  )}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'end' }}>
                  {/* Qty Control */}
                  <div style={{ display: 'flex', alignItems: 'center', border: '1px solid #ddd', borderRadius: '4px' }}>
                    <button
                      onClick={() => updateQuantity(item.item_id, item.quantity - 1)}
                      style={{ padding: '0.25rem 0.75rem', background: 'none', border: 'none', cursor: 'pointer', color: '#555' }}
                      disabled={item.quantity <= 1}
                    >-</button>
                    <span style={{ padding: '0 0.5rem', fontSize: '0.9rem' }}>{item.quantity}</span>
                    <button
                      onClick={() => updateQuantity(item.item_id, item.quantity + 1)}
                      style={{ padding: '0.25rem 0.75rem', background: 'none', border: 'none', cursor: item.item_stock !== undefined && item.quantity >= item.item_stock ? 'not-allowed' : 'pointer', color: item.item_stock !== undefined && item.quantity >= item.item_stock ? '#ccc' : '#555' }}
                      disabled={item.item_stock !== undefined && item.quantity >= item.item_stock}
                    >+</button>
                  </div>

                  <div style={{ display: 'flex', gap: '0.8rem', alignItems: 'center' }}>
                    <button
                      onClick={(e) => handleWishlistToggle(e, item.item_id)}
                      style={{ background: 'none', border: 'none', color: wishlist.includes(item.item_id) ? '#ff4d4f' : '#888', cursor: 'pointer', display: 'flex', alignItems: 'center' }}
                      title={wishlist.includes(item.item_id) ? "Remove from wishlist" : "Add to wishlist"}
                    >
                      <svg width="20" height="20" viewBox="0 0 24 24" fill={wishlist.includes(item.item_id) ? "currentColor" : "none"} stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                      </svg>
                    </button>
                    <button
                      onClick={() => removeFromCart(item.item_id)}
                      style={{ background: 'none', border: 'none', color: '#e76f51', cursor: 'pointer', display: 'flex', alignItems: 'center' }}
                      title="Remove from cart"
                    >
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="3 6 5 6 21 6"></polyline>
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                        <line x1="10" y1="11" x2="10" y2="17"></line>
                        <line x1="14" y1="11" x2="14" y2="17"></line>
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Info / Checkout Panel */}
        <div style={{
          backgroundColor: '#f9f9f9',
          padding: '2rem',
          borderRadius: 'var(--radius-lg)',
          position: 'sticky',
          top: '100px'
        }}>
          <h3 style={{ fontSize: '1.3rem', marginBottom: '1.5rem', fontWeight: 'bold' }}>Order Summary</h3>

          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem', color: '#666' }}>
            <span>Subtotal</span>
            <span>₹{cartTotal}</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem', color: '#666' }}>
            <span>Shipping</span>
            <span style={{ color: 'green' }}>Free</span>
          </div>

          <div style={{ height: '1px', backgroundColor: '#ddd', margin: '1.5rem 0' }}></div>

          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2rem', fontSize: '1.2rem', fontWeight: 'bold', color: 'var(--color-primary)' }}>
            <span>Total</span>
            <span>₹{cartTotal}</span>
          </div>

          {/* Validation to prevent checkout of OOS items */}
          {cartItems.some(i => i.item_stock === 0 || i.quantity > i.item_stock) && (
            <div style={{ padding: '0.8rem', backgroundColor: '#fee2e2', color: '#dc2626', borderRadius: '8px', fontSize: '0.9rem', marginBottom: '1rem', border: '1px solid #fca5a5' }}>
              Your cart contains items that are out of stock or exceed available quantity. Please adjust your cart to proceed.
            </div>
          )}

          <button
            onClick={() => navigate('/checkout')}
            className="btn btn-primary"
            disabled={cartItems.some(i => i.item_stock === 0 || i.quantity > i.item_stock)}
            style={{
              width: '100%',
              padding: '1rem',
              fontSize: '1rem',
              opacity: cartItems.some(i => i.item_stock === 0 || i.quantity > i.item_stock) ? 0.6 : 1,
              cursor: cartItems.some(i => i.item_stock === 0 || i.quantity > i.item_stock) ? 'not-allowed' : 'pointer'
            }}
          >
            Proceed to Checkout
          </button>

          <div style={{ marginTop: '1.5rem', display: 'flex', gap: '0.5rem', justifyContent: 'center' }}>
            {/* Secure Icon Stub */}
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#888" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
            <span style={{ fontSize: '0.8rem', color: '#888' }}>Secure Checkout</span>
          </div>
        </div>
      </div>
    </div>
  );
}
