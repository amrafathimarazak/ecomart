import { useState, useEffect } from 'react';
import axios from 'axios';
import { useSearchParams, useNavigate } from 'react-router-dom';

function OrderDetails() {
  const [searchParams] = useSearchParams();
  const orderId = searchParams.get('order_id') || '';
  const navigate = useNavigate();

  const [trackingData, setTrackingData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!orderId) {
      navigate('/profile?tab=orders');
      return;
    }
    setLoading(true);
    setError('');
    axios.get(`http://localhost:5000/api/orders/track/${orderId}`)
      .then(res => setTrackingData(res.data))
      .catch(err => {
        if (err.response && err.response.status === 404) {
          setError('Order not found.');
        } else {
          setError('Failed to load order details. Please try again.');
        }
      })
      .finally(() => setLoading(false));
  }, [orderId]);

  return (
    <div className="container" style={{ padding: '4rem 0', minHeight: '70vh', maxWidth: '800px', margin: '0 auto' }}>

      {/* Back button */}
      <button
        onClick={() => navigate('/profile?tab=orders')}
        style={{
          display: 'flex', alignItems: 'center', gap: '0.4rem',
          background: 'none', border: 'none', cursor: 'pointer',
          color: 'var(--color-primary)', fontWeight: '600',
          fontSize: '0.95rem', marginBottom: '2rem', padding: 0
        }}
      >
        ← Back to Orders
      </button>

      <h1 style={{ color: 'var(--color-primary)', fontSize: '2rem', marginBottom: '2rem' }}>
        Order #{orderId} Details
      </h1>

      {loading && <p style={{ color: '#888' }}>Loading order details...</p>}

      {error && (
        <div style={{ padding: '1rem', backgroundColor: '#fee2e2', color: '#dc2626', borderRadius: '8px' }}>
          {error}
        </div>
      )}

      {trackingData && (
        <div style={{ background: 'var(--color-surface)', padding: '2rem', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05)', border: '1px solid #eee' }}>

          {/* Order summary */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '1.5rem', marginBottom: '2.5rem' }}>
            <div>
              <strong style={{ display: 'block', color: 'var(--color-text-muted)', fontSize: '0.85rem', marginBottom: '0.3rem' }}>Order Date</strong>
              <span style={{ fontSize: '1.1rem', fontWeight: '500' }}>
                {new Date(trackingData.order.createddate).toLocaleDateString()}
              </span>
            </div>
            <div>
              <strong style={{ display: 'block', color: 'var(--color-text-muted)', fontSize: '0.85rem', marginBottom: '0.3rem' }}>Amount</strong>
              <span style={{ fontSize: '1.1rem', fontWeight: '500' }}>
                ₹{parseFloat(trackingData.order.totalamount).toFixed(2)}
              </span>
            </div>
            <div>
              <strong style={{ display: 'block', color: 'var(--color-text-muted)', fontSize: '0.85rem', marginBottom: '0.3rem' }}>Status</strong>
              <span style={{
                padding: '0.3rem 0.8rem', borderRadius: '999px', fontSize: '0.9rem', fontWeight: '600',
                backgroundColor: trackingData.order.status === 'Delivered' ? '#dcfce7' : trackingData.order.status === 'Cancelled' ? '#fee2e2' : '#dbeafe',
                color: trackingData.order.status === 'Delivered' ? '#166534' : trackingData.order.status === 'Cancelled' ? '#dc2626' : '#1e40af'
              }}>
                {trackingData.order.status.charAt(0).toUpperCase() + trackingData.order.status.slice(1)}
              </span>
            </div>
          </div>

          {/* Delivery info */}
          <div style={{ background: '#f8fafc', padding: '1.5rem', borderRadius: '12px', border: '1px solid #e2e8f0', marginBottom: '2.5rem' }}>
            <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-primary)', marginBottom: '1rem' }}>
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="1" y="3" width="15" height="13" />
                <polygon points="16 8 20 8 23 11 23 16 16 16 16 8" />
                <circle cx="5.5" cy="18.5" r="2.5" />
                <circle cx="18.5" cy="18.5" r="2.5" />
              </svg>
              Delivery Information
            </h4>

            {trackingData.delivery ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                <p style={{ margin: 0, fontSize: '1.05rem' }}><strong>Courier Partner:</strong> {trackingData.delivery.courier_name || 'N/A'}</p>
                <p style={{ margin: 0, fontSize: '1.05rem' }}><strong>Courier Phone:</strong> {trackingData.delivery.courier_ph || 'N/A'}</p>
                <p style={{ margin: 0, fontSize: '1.05rem' }}><strong>Assigned On:</strong> {new Date(trackingData.delivery.assigndate).toLocaleDateString()}</p>
                <p style={{ margin: 0, fontSize: '1.05rem', color: '#0ea5e9' }}><strong>Delivery Status:</strong> {trackingData.delivery.delivery_status}</p>

                {trackingData.delivery.delivery_status === 'Delivered' && (
                  <div style={{ marginTop: '1rem', padding: '1rem', background: '#dcfce7', color: '#166534', borderRadius: '8px', borderLeft: '4px solid #16a34a' }}>
                    ✓ Your package has been successfully delivered.
                  </div>
                )}
                {trackingData.delivery.delivery_status === 'Picked Up' && (
                  <div style={{ marginTop: '1rem', padding: '1rem', background: '#dcfce7', color: '#166534', borderRadius: '8px', borderLeft: '4px solid #16a34a' }}>
                    ✓ The courier has picked up your package and it is on the way!
                  </div>
                )}
              </div>
            ) : (
              <p style={{ color: 'var(--color-text-muted)', fontStyle: 'italic' }}>
                Delivery details will appear here once a courier partner is assigned to your order.
              </p>
            )}
          </div>

          {/* Ordered Items */}
          <div style={{ background: '#fff', padding: '1.5rem', borderRadius: '12px', border: '1px solid #e2e8f0' }}>
            <h4 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--color-primary)', marginBottom: '1.5rem' }}>
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                <line x1="3" y1="6" x2="21" y2="6"></line>
                <path d="M16 10a4 4 0 0 1-8 0"></path>
              </svg>
              Ordered Items
            </h4>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {trackingData.items && trackingData.items.map((item, index) => {
                // Image Helper Logic (reused across frontend)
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

                return (
                  <div key={index} style={{ display: 'flex', alignItems: 'center', gap: '1rem', paddingBottom: '1rem', borderBottom: index !== trackingData.items.length - 1 ? '1px solid #eee' : 'none' }}>
                    <div style={{ width: '60px', height: '60px', borderRadius: '6px', overflow: 'hidden', flexShrink: 0, border: '1px solid #f0f0f0' }}>
                      <img src={getProductImage(item)} alt={item.item_name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                    </div>
                    <div style={{ flex: 1 }}>
                      <h5 style={{ margin: '0 0 0.2rem 0', fontSize: '1rem', color: 'var(--color-text-main)' }}>{item.item_name}</h5>
                      <span style={{ fontSize: '0.85rem', color: '#666' }}>Qty: {item.quantity} × ₹{item.price}</span>
                    </div>
                    <div style={{ fontWeight: '600', color: 'var(--color-text-main)' }}>
                      ₹{(item.quantity * item.price).toFixed(2)}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

        </div>
      )}
    </div>
  );
}

export default OrderDetails;
