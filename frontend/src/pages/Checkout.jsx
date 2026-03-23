import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import api from '../services/api';
import confetti from 'canvas-confetti';

export default function Checkout() {
  const { cartItems, cartTotal, clearCart } = useCart();
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);
  const [paymentMode, setPaymentMode] = useState('cash'); // Default to COD
  const [address, setAddress] = useState('');
  const [savedAddresses, setSavedAddresses] = useState([]);
  const [selectedAddressId, setSelectedAddressId] = useState('new'); // 'new' or an ID
  const [orderSuccessId, setOrderSuccessId] = useState(null);
  const [successOrderDetails, setSuccessOrderDetails] = useState({ total: 0, mode: '' });

  // Card Details State
  const [cardDetails, setCardDetails] = useState({
    cardNumber: '',
    expiryDate: '',
    cvv: ''
  });
  const [cardError, setCardError] = useState('');

  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    if (!storedUser) {
      navigate('/login');
      return;
    }
    const u = JSON.parse(storedUser);
    setUser(u);

    // Pre-fill address if available in user details
    if (u.details && u.details.cust_address) {
      setAddress(`${u.details.cust_address}, ${u.details.cust_pin}`);
    }

    // Fetch saved addresses
    if (u.details && u.details.customer_id) {
      api.get(`/api/addresses/${u.details.customer_id}`)
        .then(res => {
          setSavedAddresses(res.data);
          const defaultAddr = res.data.find(a => a.is_default);
          if (defaultAddr) {
            setSelectedAddressId(defaultAddr.address_id);
          } else if (res.data.length > 0) {
            setSelectedAddressId(res.data[0].address_id);
          }
        })
        .catch(err => console.error("Failed to fetch addresses:", err));
    }
  }, [navigate]);

  const handlePlaceOrder = async () => {
    let finalAddress = address;

    if (selectedAddressId !== 'new') {
      const selected = savedAddresses.find(a => a.address_id === selectedAddressId);
      if (selected) {
        finalAddress = `${selected.address_line}, PIN: ${selected.pin_code}`;
      }
    }

    if (!finalAddress || finalAddress.trim() === '') {
      alert('Please enter or select a delivery address.');
      return;
    }

    // Card Validation
    if (paymentMode === 'card') {
      const { cardNumber, expiryDate, cvv } = cardDetails;
      if (!cardNumber || cardNumber.replace(/\s/g, '').length !== 16 || isNaN(cardNumber.replace(/\s/g, ''))) {
        setCardError('Please enter a valid 16-digit card number.');
        return;
      }
      if (!expiryDate || !/^(0[1-9]|1[0-2])\/([0-9]{2})$/.test(expiryDate)) {
        setCardError('Please enter a valid expiry date (MM/YY).');
        return;
      }

      // Strict Expiry Date Validation
      const [expMonth, expYearStr] = expiryDate.split('/');
      const expYear = parseInt('20' + expYearStr, 10);
      const currentDate = new Date();
      const currentYear = currentDate.getFullYear();
      const currentMonth = currentDate.getMonth() + 1; // 0-indexed

      if (expYear < currentYear || (expYear === currentYear && parseInt(expMonth, 10) < currentMonth)) {
        setCardError('The expiry date has exceeded. Card is expired.');
        return;
      }

      if (!cvv || cvv.length < 3 || cvv.length > 4 || isNaN(cvv)) {
        setCardError('Please enter a valid 3 or 4 digit CVV.');
        return;
      }
      setCardError(''); // Clear errors if valid
    }

    setLoading(true);
    try {
      // Prepare order data
      // We use 'customer_id' from the user object. 
      // Note: tbl_login usually doesn't have customer_id directly unless we fetched it during login.
      // Our updated Login.jsx DOES fetch customer details!

      const customerId = user.details ? user.details.customer_id : user.id;
      // Fallback to user.id if details missing, though schema expects customer_id. 
      // If user is freshly registered, details might be missing if we didn't refetch? 
      // Actually Login.jsx fetches details.

      const payload = {
        customer_id: customerId,
        cart_items: cartItems,
        total_amount: cartTotal,
        payment_mode: paymentMode,
        delivery_address: finalAddress // Add address to payload if the backend is updated to accept it later, currently backend uses tbl_payment/tbl_customer defaults but it's good practice. (Wait, the backend currently gets address from tbl_customer during Staff Assignment. We might need to update that if we want per-order addresses. For now, we will pass it anyway.)
      };

      const response = await api.post('/api/orders', payload);
      console.log('Order Success:', response.data);

      setSuccessOrderDetails({ total: cartTotal, mode: paymentMode });
      clearCart();
      setOrderSuccessId(response.data.order_id);

      // Trigger Confetti Party Pop!
      confetti({
        particleCount: 150,
        spread: 80,
        origin: { y: 0.6 },
        colors: ['#2F5233', '#B1D8B7', '#F4E8C1'] // Ecomart theme colors
      });

    } catch (err) {
      console.error('Order Error:', err);
      alert('Failed to place order. ' + (err.response?.data?.error || 'Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  if (cartItems.length === 0 && !orderSuccessId) {
    return <div className="container" style={{ padding: '4rem' }}>Your cart is empty.</div>;
  }

  return (
    <div className="container fade-in" style={{ padding: '4rem 2rem', maxWidth: '800px' }}>
      <h1 style={{ fontSize: '2.5rem', marginBottom: '2rem', color: 'var(--color-primary)' }}>Checkout</h1>

      <div style={{ display: 'grid', gap: '2rem' }}>
        {/* 1. Shipping Address */}
        <div style={{ padding: '1.5rem', border: '1px solid #ddd', borderRadius: '8px', backgroundColor: 'white' }}>
          <h2 style={{ fontSize: '1.2rem', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ background: 'var(--color-secondary)', color: 'white', width: '24px', height: '24px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem' }}>1</span>
            Shipping Address
          </h2>

          {savedAddresses.length > 0 && (
            <div style={{ marginBottom: '1.5rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
              <label style={{ fontWeight: '500', color: '#555', marginBottom: '0.5rem' }}>Select a Saved Address:</label>
              {savedAddresses.map(addr => (
                <label key={addr.address_id} style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', padding: '1rem', border: selectedAddressId === addr.address_id ? '2px solid var(--color-primary)' : '1px solid #ddd', borderRadius: '6px', cursor: 'pointer', backgroundColor: selectedAddressId === addr.address_id ? '#fcfdfc' : 'white' }}>
                  <input
                    type="radio"
                    name="addressSelection"
                    value={addr.address_id}
                    checked={selectedAddressId === addr.address_id}
                    onChange={(e) => setSelectedAddressId(parseInt(e.target.value))}
                    style={{ marginTop: '4px' }}
                  />
                  <div>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontWeight: '600', color: '#333' }}>{addr.address_line}</span>
                      {addr.is_default && <span style={{ background: 'var(--color-primary)', color: 'white', padding: '2px 6px', borderRadius: '10px', fontSize: '0.65rem', fontWeight: 'bold' }}>DEFAULT</span>}
                    </div>
                    <div style={{ fontSize: '0.9rem', color: '#666' }}>PIN: {addr.pin_code}</div>
                  </div>
                </label>
              ))}

              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '1rem', border: selectedAddressId === 'new' ? '2px solid var(--color-primary)' : '1px solid #ddd', borderRadius: '6px', cursor: 'pointer' }}>
                <input
                  type="radio"
                  name="addressSelection"
                  value="new"
                  checked={selectedAddressId === 'new'}
                  onChange={(e) => setSelectedAddressId('new')}
                />
                <span style={{ fontWeight: '500' }}>Enter a new address below</span>
              </label>
            </div>
          )}

          {selectedAddressId === 'new' && (
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', color: '#555', fontWeight: '500' }}>New Delivery Address</label>
              <textarea
                value={address}
                onChange={(e) => setAddress(e.target.value)}
                placeholder="Enter your full delivery address"
                rows="3"
                style={{ width: '100%', padding: '0.8rem', borderRadius: '4px', border: '1px solid #ccc', resize: 'vertical' }}
              />
              <small style={{ color: '#888', display: 'block', marginTop: '0.5rem' }}>Note: This address will be used for this order but not saved to your profile.</small>
            </div>
          )}
        </div>

        {/* 2. Payment Method */}
        <div style={{ padding: '1.5rem', border: '1px solid #ddd', borderRadius: '8px', backgroundColor: 'white' }}>
          <h2 style={{ fontSize: '1.2rem', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{ background: 'var(--color-secondary)', color: 'white', width: '24px', height: '24px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.9rem' }}>2</span>
            Payment Method
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '0.5rem', border: paymentMode === 'cash' ? '2px solid var(--color-primary)' : '1px solid #ddd', borderRadius: '4px', cursor: 'pointer' }}>
              <input
                type="radio"
                name="payment"
                value="cash"
                checked={paymentMode === 'cash'}
                onChange={(e) => setPaymentMode(e.target.value)}
              />
              Cash on Delivery (COD)
            </label>
            <label style={{ display: 'flex', alignItems: 'center', gap: '10px', padding: '0.5rem', border: paymentMode === 'card' ? '2px solid var(--color-primary)' : '1px solid #ddd', borderRadius: '4px', cursor: 'pointer' }}>
              <input
                type="radio"
                name="payment"
                value="card"
                checked={paymentMode === 'card'}
                onChange={(e) => {
                  setPaymentMode(e.target.value);
                  setCardError(''); // Reset errors on toggle
                }}
              />
              Credit/Debit Card
            </label>

            {/* Mock Credit Card Form */}
            {paymentMode === 'card' && (
              <div style={{ marginTop: '1rem', padding: '1rem', border: '1px solid #eee', borderRadius: '8px', backgroundColor: '#fafafa', animation: 'fadeIn 0.3s ease' }}>
                <div style={{ marginBottom: '1rem' }}>
                  <label style={{ display: 'block', fontSize: '0.9rem', marginBottom: '0.3rem', color: '#555' }}>Card Number</label>
                  <input
                    type="text"
                    placeholder="0000 0000 0000 0000"
                    maxLength="19"
                    value={cardDetails.cardNumber}
                    onChange={(e) => {
                      // Strip all non-digits
                      let val = e.target.value.replace(/\D/g, '');
                      // Restrict to max 16 digits
                      if (val.length > 16) val = val.slice(0, 16);
                      // Add spaces every 4 digits
                      val = val.replace(/(\d{4})(?=\d)/g, '$1 ');
                      setCardDetails({ ...cardDetails, cardNumber: val });
                    }}
                    pattern="^[\d\s]{19}$"
                    title="Please enter a valid 16-digit card number"
                    required={paymentMode === 'card'}
                    style={{ width: '100%', padding: '0.6rem', borderRadius: '4px', border: '1px solid #ccc' }}
                  />
                </div>
                <div style={{ display: 'flex', gap: '1rem' }}>
                  <div style={{ flex: 1 }}>
                    <label style={{ display: 'block', fontSize: '0.9rem', marginBottom: '0.3rem', color: '#555' }}>Expiry Date</label>
                    <input
                      type="text"
                      placeholder="MM/YY"
                      maxLength="5"
                      value={cardDetails.expiryDate}
                      onChange={(e) => {
                        let val = e.target.value.replace(/\D/g, '');
                        if (val.length > 4) val = val.slice(0, 4);
                        if (val.length >= 2) {
                          let month = parseInt(val.slice(0, 2), 10);
                          if (month > 12) month = 12;
                          if (month === 0) month = 1;
                          let monthStr = month < 10 ? `0${month}` : `${month}`;
                          if (val.length === 2 && e.target.value.endsWith('/')) {
                            val = monthStr; // Allow backspacing over slash
                          } else {
                            val = monthStr + (val.length > 2 ? '/' + val.slice(2) : (val.length === 2 && !e.target.value.endsWith('/') ? '/' : ''));
                          }
                        }
                        setCardDetails({ ...cardDetails, expiryDate: val });
                      }}
                      pattern="^(0[1-9]|1[0-2])\/([0-9]{2})$"
                      title="Expiry date must be in MM/YY format"
                      required={paymentMode === 'card'}
                      style={{ width: '100%', padding: '0.6rem', borderRadius: '4px', border: '1px solid #ccc' }}
                    />
                  </div>
                  <div style={{ flex: 1 }}>
                    <label style={{ display: 'block', fontSize: '0.9rem', marginBottom: '0.3rem', color: '#555' }}>CVV</label>
                    <input
                      type="password"
                      placeholder="123"
                      maxLength="4"
                      value={cardDetails.cvv}
                      onChange={(e) => {
                        // Allow only up to 4 numbers
                        let val = e.target.value.replace(/\D/g, '');
                        if (val.length > 4) val = val.slice(0, 4);
                        setCardDetails({ ...cardDetails, cvv: val });
                      }}
                      pattern="^[0-9]{3,4}$"
                      title="CVV must be 3 or 4 digits"
                      required={paymentMode === 'card'}
                      style={{ width: '100%', padding: '0.6rem', borderRadius: '4px', border: '1px solid #ccc' }}
                    />
                  </div>
                </div>
                {cardError && (
                  <div style={{ color: '#dc2626', fontSize: '0.85rem', marginTop: '0.8rem', padding: '0.5rem', backgroundColor: '#fee2e2', borderRadius: '4px' }}>
                    {cardError}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* 3. Order Summary */}
        <div style={{ padding: '1.5rem', border: '1px solid #ddd', borderRadius: '8px', backgroundColor: '#f9f9f9' }}>
          <h2 style={{ fontSize: '1.2rem', marginBottom: '1rem' }}>Order Summary</h2>
          <div style={{ marginBottom: '1rem' }}>
            {cartItems.map(item => (
              <div key={item.item_id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                <span>{item.quantity} x {item.item_name}</span>
                <span>₹{item.item_price * item.quantity}</span>
              </div>
            ))}
          </div>
          <div style={{ borderTop: '1px solid #ddd', paddingTop: '1rem', display: 'flex', justifyContent: 'space-between', fontWeight: 'bold', fontSize: '1.2rem' }}>
            <span>Total to Pay</span>
            <span>₹{cartTotal}</span>
          </div>
        </div>

        <button
          onClick={handlePlaceOrder}
          disabled={loading}
          className="btn btn-primary"
          style={{ padding: '1rem', fontSize: '1.1rem', marginTop: '1rem' }}
        >
          {loading ? 'Processing...' : 'Place Order'}
        </button>
      </div>

      {/* Success Modal */}
      {orderSuccessId && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000, animation: 'fadeIn 0.3s' }}>
          <div style={{ background: 'white', padding: '2.5rem', borderRadius: '12px', textAlign: 'center', maxWidth: '450px', width: '90%', animation: 'popIn 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275)' }}>
            <div style={{ width: '70px', height: '70px', borderRadius: '50%', backgroundColor: '#dcfce7', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem auto' }}>
              <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#16a34a" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="20 6 9 17 4 12"></polyline>
              </svg>
            </div>
            <h2 style={{ fontSize: '1.8rem', color: '#166534', marginBottom: '0.5rem' }}>
              {successOrderDetails.mode === 'card' ? 'Successfully Paid!' : 'Order Placed Successfully!'}
            </h2>
            <p style={{ color: '#666', marginBottom: '1.5rem', fontSize: '1rem' }}>
              Thank you for shopping sustainably. Your order has been placed.
            </p>

            <div style={{ backgroundColor: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '1.2rem', marginBottom: '1.5rem', textAlign: 'left' }}>
              <h3 style={{ fontSize: '1.1rem', marginBottom: '1rem', color: 'var(--color-text-main)', borderBottom: '1px solid #e2e8f0', paddingBottom: '0.5rem' }}>Order Details</h3>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.8rem', fontSize: '0.95rem', color: '#444' }}>
                <div style={{ fontWeight: '500', color: '#666' }}>Order ID:</div>
                <div style={{ textAlign: 'right', fontWeight: 'bold' }}>#{orderSuccessId}</div>

                <div style={{ fontWeight: '500', color: '#666' }}>Amount Paid:</div>
                <div style={{ textAlign: 'right', fontWeight: 'bold', color: 'var(--color-primary)' }}>
                  ₹{successOrderDetails.total} {successOrderDetails.mode === 'card' ? '(Paid)' : '(Not Paid)'}
                </div>

                <div style={{ fontWeight: '500', color: '#666' }}>Payment Mode:</div>
                <div style={{ textAlign: 'right' }}>
                  {successOrderDetails.mode === 'card' ? '💳 Credit/Debit Card' : '💵 Cash on Delivery'}
                </div>
              </div>
            </div>

            {/* Simulated SMS Notification */}
            <div style={{ backgroundColor: '#fff', border: '1px solid #e2e8f0', borderRadius: '8px', padding: '1rem', marginBottom: '2rem', textAlign: 'left', display: 'flex', gap: '12px', alignItems: 'center' }}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#64748b" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0 }}>
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
              </svg>
              <div>
                <span style={{ display: 'block', fontSize: '0.8rem', fontWeight: 'bold', color: '#64748b', textTransform: 'uppercase', letterSpacing: '0.5px' }}>SMS Sent to Registered Number</span>
              </div>
            </div>

            <button
              onClick={() => navigate('/profile?tab=orders')}
              className="btn btn-primary"
              style={{ width: '100%', padding: '0.8rem' }}
            >
              View My Orders
            </button>
          </div>
          <style>{`
            @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
            @keyframes popIn { 
              0% { opacity: 0; transform: scale(0.8); } 
              100% { opacity: 1; transform: scale(1); } 
            }
          `}</style>
        </div>
      )}
    </div>
  );
}
