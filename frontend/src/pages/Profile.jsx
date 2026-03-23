import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import api from '../services/api';
import { useCart } from '../context/CartContext';

export default function Profile() {
  const navigate = useNavigate();
  const location = useLocation();
  const [user, setUser] = useState(null);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [wishlistItems, setWishlistItems] = useState([]);
  const [wishlistLoading, setWishlistLoading] = useState(true);
  const [addresses, setAddresses] = useState([]);
  const [newAddress, setNewAddress] = useState({ line: '', pin: '' });
  const [addressLoading, setAddressLoading] = useState(false);

  const searchParams = new URLSearchParams(location.search);
  const tabParam = searchParams.get('tab');
  const [activeTab, setActiveTab] = useState(tabParam || 'personal');

  useEffect(() => {
    if (tabParam) {
      setActiveTab(tabParam);
    }
  }, [tabParam]);

  // Edit State
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    f_name: '',
    l_name: '',
    phone: '',
    address: '',
    email: '',
    password: ''
  });
  const [updateMsg, setUpdateMsg] = useState('');

  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    if (!storedUser) {
      navigate('/login');
      return;
    }
    const parsedUser = JSON.parse(storedUser);
    setUser(parsedUser);

    // Initialize form data
    if (parsedUser.details) {
      setFormData({
        f_name: parsedUser.details.cust_fname || parsedUser.details.f_name || parsedUser.details.courier_name || '',
        l_name: parsedUser.details.cust_lname || parsedUser.details.l_name || '',
        phone: parsedUser.details.cust_phone || parsedUser.details.staff_phone || parsedUser.details.courier_ph || '',
        address: parsedUser.details.cust_address || parsedUser.details.courier_addr || '',
        email: parsedUser.email || '',
        password: '' // Keep empty
      });
    }
  }, [navigate]);

  useEffect(() => {
    if (user && user.type === 'customer' && user.details && user.details.customer_id) {
      fetchOrders();
      fetchWishlist();
      fetchAddresses();
    } else if (user) {
      setLoading(false);
    }
  }, [user]);

  const fetchWishlist = async () => {
    try {
      setWishlistLoading(true);
      const response = await api.get(`/api/wishlist?customer_id=${user.details.customer_id}`);
      setWishlistItems(response.data);
    } catch (err) {
      console.error("Failed to fetch wishlist", err);
    } finally {
      setWishlistLoading(false);
    }
  };

  const fetchAddresses = async () => {
    try {
      const response = await api.get(`/api/addresses/${user.details.customer_id}`);
      setAddresses(response.data);
    } catch (err) {
      console.error("Failed to fetch addresses", err);
    }
  };

  const handleAddAddress = async (e) => {
    e.preventDefault();
    if (!newAddress.line || !newAddress.pin) return;
    setAddressLoading(true);
    try {
      await api.post('/api/addresses', {
        customer_id: user.details.customer_id,
        address_line: newAddress.line,
        pin_code: newAddress.pin,
        is_default: addresses.length === 0
      });
      setNewAddress({ line: '', pin: '' });
      fetchAddresses();
    } catch (err) {
      console.error("Failed to add address", err);
      alert("Failed to add address");
    } finally {
      setAddressLoading(false);
    }
  };

  const handleDeleteAddress = async (id) => {
    try {
      await api.delete(`/api/addresses/${id}`);
      fetchAddresses();
    } catch (err) {
      console.error("Failed to delete address", err);
    }
  };

  const handleSetDefaultAddress = async (id) => {
    try {
      await api.post(`/api/addresses/${id}/default`, { customer_id: user.details.customer_id });
      fetchAddresses();
    } catch (err) {
      console.error("Failed to set default address", err);
    }
  };

  const fetchOrders = async () => {
    try {
      const response = await api.get(`/api/customer/orders?customer_id=${user.details.customer_id}`);
      setOrders(response.data);
    } catch (err) {
      console.error("Failed to fetch orders", err);
    } finally {
      setLoading(false);
    }
  };

  const { reorderItems } = useCart();

  const handleLogout = () => {
    localStorage.removeItem('user');
    window.location.href = '/login';
  };

  const handleReorder = async (orderId) => {
    try {
      const response = await api.get(`/api/orders/reorder/${orderId}`);
      const items = response.data;
      reorderItems(items);
      navigate('/cart');
    } catch (err) {
      console.error("Failed to reorder", err);
      alert("Failed to fetch order items for reorder.");
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSave = async () => {
    try {
      setUpdateMsg('Updating...');
      const payload = {
        login_id: user.id,
        type: user.type,
        firstName: formData.f_name, // Mapping for backend consistency if needed
        l_name: formData.l_name,
        phone: formData.phone,
        address: formData.address,
        email: formData.email,
        password: formData.password
      };

      const response = await api.post('/api/profile/update', payload);

      if (response.status === 200) {
        setUpdateMsg('Profile updated successfully!');
        setIsEditing(false);

        // Update Local Storage
        const updatedUser = { ...user, email: formData.email };
        if (!updatedUser.details) updatedUser.details = {};

        // Update specific fields based on type for display
        if (user.type === 'customer') {
          updatedUser.details.cust_fname = formData.f_name;
          updatedUser.details.cust_lname = formData.l_name;
          updatedUser.details.cust_phone = formData.phone;
          updatedUser.details.cust_address = formData.address;
        } else if (user.type === 'staff') {
          updatedUser.details.f_name = formData.f_name;
          updatedUser.details.l_name = formData.l_name;
          updatedUser.details.staff_phone = formData.phone;
        } else if (user.type === 'courier') {
          updatedUser.details.courier_name = formData.f_name;
          updatedUser.details.courier_ph = formData.phone;
          updatedUser.details.courier_addr = formData.address;
        }

        localStorage.setItem('user', JSON.stringify(updatedUser));
        setUser(updatedUser);
      }
    } catch (err) {
      console.error('Update failed', err);
      setUpdateMsg('Update failed. Please try again.');
    }
  };

  // Removed: const [activeTab, setActiveTab] = useState('personal');

  // Add styles for the save button
  useEffect(() => {
    const style = document.createElement('style');
    style.innerHTML = `
      .profile-save-btn {
        background-color: #a8b0a9;
        color: white;
        padding: 0.8rem 2.5rem;
        border-radius: 6px;
        font-size: 1rem;
        font-weight: 600;
        border: none;
        cursor: pointer;
        transition: background-color 0.2s ease;
      }
      .profile-save-btn:hover, .profile-save-btn:active {
        background-color: #222;
      }
    `;
    document.head.appendChild(style);
    return () => {
      document.head.removeChild(style);
    };
  }, []);

  if (!user) return null;

  const sidebarItems = [
    { id: 'personal', label: user.type === 'courier' ? 'Manage Profile' : 'Personal Details', desc: user.type === 'courier' ? 'Name, email, phone' : 'Name, email, phone' },
  ];

  if (user.type === 'customer') {
    sidebarItems.push({ id: 'addresses', label: 'Addresses', desc: 'Manage delivery addresses' });
  }

  if (user.type === 'courier') {
    sidebarItems.push({ id: 'addresses', label: 'My Address', desc: 'Manage your address' });
  }

  // Only show orders for customers
  if (user.type === 'customer') {
    sidebarItems.push({ id: 'orders', label: 'Orders', desc: 'Check online orders' });
    sidebarItems.push({ id: 'wishlist', label: 'Wishlist', desc: 'Your saved products' });
  }

  return (
    <div className="container fade-in" style={{ padding: '4rem 2rem', maxWidth: '1200px', margin: '0 auto' }}>
      {activeTab !== 'wishlist' && (
        <div style={{ marginBottom: '3rem' }}>
          <h1 style={{ fontSize: '2.5rem', color: 'var(--color-primary)', marginBottom: '0.5rem' }}>My Profile</h1>
          <p style={{ color: '#666' }}>
            Welcome back, {user.details?.cust_fname || user.details?.f_name || user.email}!
          </p>
        </div>
      )}

      <div style={{ display: activeTab === 'wishlist' ? 'block' : 'grid', gridTemplateColumns: activeTab === 'wishlist' ? 'none' : 'minmax(250px, 300px) 1fr', gap: '3rem', alignItems: 'start' }}>
        {/* Sidebar Navigation */}
        {activeTab !== 'wishlist' && (
          <div style={{ 
            display: 'flex', 
            flexDirection: 'column', 
            gap: '0.8rem',
            background: user.type === 'courier' ? '#1e3a29' : 'transparent',
            padding: user.type === 'courier' ? '2rem 1rem' : '0',
            borderRadius: user.type === 'courier' ? '12px' : '0',
            color: user.type === 'courier' ? 'white' : 'inherit',
            minHeight: user.type === 'courier' ? 'calc(100vh - 160px)' : 'auto',
            position: user.type === 'courier' ? 'sticky' : 'static',
            top: user.type === 'courier' ? '100px' : '0',
            boxShadow: user.type === 'courier' ? '0 10px 30px rgba(0,0,0,0.1)' : 'none',
            fontFamily: user.type === 'courier' ? "'Poppins', sans-serif" : 'inherit'
          }}>
            {user.type === 'courier' && (
              <div style={{ marginBottom: '2.5rem', padding: '0 0.5rem' }}>
                <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.5)', fontWeight: '600', letterSpacing: '1px', marginBottom: '0.5rem', textTransform: 'uppercase' }}>
                    Management
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <div style={{ background: 'rgba(255,255,255,0.1)', padding: '6px', borderRadius: '6px' }}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="3" y1="9" x2="21" y2="9"/></svg>
                  </div>
                  <span style={{ fontWeight: '700', fontSize: '1rem', letterSpacing: '0.5px' }}>Courier Dashboard</span>
                </div>
              </div>
            )}
            {/* Sidebar Navigation Items - Using <div> to avoid global <nav> CSS conflicts */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {sidebarItems.map(item => (
                <div
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '1rem',
                    padding: '1.2rem',
                    borderRadius: '10px',
                    cursor: 'pointer',
                    backgroundColor: activeTab === item.id 
                      ? (user.type === 'courier' ? 'rgba(255,255,255,0.2)' : '#f5f5f5') 
                      : 'transparent',
                    borderLeft: user.type === 'courier' ? 'none' : (activeTab === item.id ? '4px solid var(--color-primary)' : '4px solid transparent'),
                    color: activeTab === item.id 
                      ? (user.type === 'courier' ? 'white' : 'var(--color-primary)') 
                      : (user.type === 'courier' ? 'rgba(255,255,255,0.7)' : 'inherit'),
                    transition: 'all 0.2s ease',
                    fontWeight: activeTab === item.id ? '600' : '500'
                  }}
                >
                  <div>
                    <div style={{ marginBottom: '2px' }}>
                      {item.label}
                    </div>
                    <div style={{ fontSize: '0.75rem', opacity: 0.6 }}>{item.desc}</div>
                  </div>
                </div>
              ))}
            </div>

            {user.type === 'courier' && (
              <button
                onClick={() => navigate('/courier/dashboard')}
                style={{
                  marginTop: 'auto',
                  backgroundColor: 'rgba(255,255,255,0.1)',
                  color: 'white',
                  border: 'none',
                  padding: '12px',
                  borderRadius: '10px',
                  cursor: 'pointer',
                  fontWeight: '600',
                  fontSize: '0.85rem',
                  width: '100%',
                  textAlign: 'center',
                  transition: 'all 0.2s',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '8px'
                }}
                onMouseOver={(e) => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.2)'}
                onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.1)'}
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>
                BACK TO DASHBOARD
              </button>
            )}

            <button
              onClick={handleLogout}
              style={{
                marginTop: user.type === 'courier' ? '0.8rem' : '1.5rem',
                backgroundColor: user.type === 'courier' ? 'transparent' : '#dc3545',
                color: user.type === 'courier' ? '#fb7185' : 'white',
                border: user.type === 'courier' ? 'none' : 'none',
                padding: user.type === 'courier' ? '12px' : '1rem',
                borderRadius: '10px',
                cursor: 'pointer',
                fontWeight: '600',
                fontSize: user.type === 'courier' ? '0.85rem' : '0.9rem',
                width: '100%',
                textAlign: user.type === 'courier' ? 'left' : 'center',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px'
              }}
              onMouseOver={(e) => {
                if (user.type === 'courier') e.target.style.background = 'rgba(255,0,0,0.05)';
                else e.target.style.backgroundColor = '#c82333';
              }}
              onMouseOut={(e) => {
                if (user.type === 'courier') e.target.style.background = 'transparent';
                else e.target.style.backgroundColor = '#dc3545';
              }}
            >
              {user.type === 'courier' && <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" y1="12" x2="9" y2="12" /></svg>}
              LOGOUT
            </button>
          </div>
        )}

        {/* Main Content Area */}
        <div style={{ background: activeTab === 'wishlist' ? 'transparent' : 'white', padding: activeTab === 'wishlist' ? '0' : '3rem', borderRadius: activeTab === 'wishlist' ? '0' : '12px', boxShadow: activeTab === 'wishlist' ? 'none' : '0 4px 20px rgba(0,0,0,0.03)' }}>
          {updateMsg && <div style={{ padding: '1rem', backgroundColor: updateMsg.includes('success') ? '#d4edda' : '#f8d7da', color: updateMsg.includes('success') ? '#155724' : '#721c24', borderRadius: '8px', marginBottom: '2rem' }}>{updateMsg}</div>}

          {/* Tab Content: Personal Details */}
          {activeTab === 'personal' && (
            <div className="fade-in">
              <h2 style={{ fontSize: '1.5rem', marginBottom: '2rem', color: 'var(--color-text-main)', display: 'flex', justifyContent: 'space-between' }}>
                Personal Details
              </h2>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>
                    {user.type === 'courier' ? 'Full Name' : 'First Name'}
                  </label>
                  <input type="text" name="f_name" value={formData.f_name} onChange={handleChange} style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }} />
                </div>
                {user.type !== 'courier' && (
                  <div>
                    <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>Last Name</label>
                    <input type="text" name="l_name" value={formData.l_name} onChange={handleChange} style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }} />
                  </div>
                )}
                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>Phone Number</label>
                  <input type="tel" name="phone" value={formData.phone} onChange={(e) => setFormData({ ...formData, phone: e.target.value.replace(/\D/g, '').slice(0, 10) })} maxLength="10" minLength="10" pattern="[0-9]{10}" title="10-digit phone number" style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }} />
                </div>
                <div>
                  <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>Email ID</label>
                  <input type="email" name="email" value={formData.email} onChange={handleChange} style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }} />
                </div>

                <div style={{ gridColumn: '1 / -1', marginTop: '1.5rem' }}>
                  <label style={{ display: 'block', marginBottom: '0.5rem', color: '#555', fontWeight: '600' }}>Change Password (Optional)</label>
                  <input type="password" name="password" placeholder="New Password" value={formData.password} onChange={handleChange} style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }} />
                </div>
                <div style={{ gridColumn: '1 / -1', marginTop: '1rem' }}>
                  <button onClick={handleSave} className="profile-save-btn">SAVE</button>
                </div>
              </div>
            </div>
          )}

          {/* Tab Content: Addresses */}
          {activeTab === 'addresses' && (
            <div className="fade-in">
              <h2 style={{ fontSize: '1.5rem', marginBottom: '2rem', color: 'var(--color-text-main)' }}>My Addresses</h2>

              {user.type === 'customer' ? (
                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(300px, 1fr) minmax(350px, 400px)', gap: '3rem', alignItems: 'start' }}>
                  {/* ... customer address logic remains ... */}
                  {/* List of Addresses */}
                  <div>
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem', color: '#555' }}>Saved Addresses</h3>
                    {addresses.length === 0 ? (
                      <div style={{ padding: '2rem', backgroundColor: '#f9f9f9', borderRadius: '8px', textAlign: 'center', color: '#666' }}>
                        No addresses saved yet.
                      </div>
                    ) : (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                        {addresses.map(addr => (
                          <div key={addr.address_id} style={{
                            padding: '1.5rem',
                            border: addr.is_default ? '2px solid var(--color-primary)' : '1px solid #eee',
                            borderRadius: '8px',
                            backgroundColor: addr.is_default ? '#f8fdf9' : 'white',
                            position: 'relative'
                          }}>
                            {addr.is_default && (
                              <span style={{ position: 'absolute', top: '-10px', right: '15px', background: 'var(--color-primary)', color: 'white', padding: '2px 10px', borderRadius: '10px', fontSize: '0.75rem', fontWeight: '600' }}>DEFAULT</span>
                            )}
                            <p style={{ margin: '0 0 0.5rem 0', lineHeight: '1.5', color: '#333' }}>{addr.address_line}</p>
                            <p style={{ margin: '0 0 1rem 0', color: '#666', fontWeight: '500' }}>PIN: {addr.pin_code}</p>
                            <div style={{ display: 'flex', gap: '1rem', borderTop: '1px solid #eee', paddingTop: '1rem' }}>
                              {!addr.is_default && (
                                <button onClick={() => handleSetDefaultAddress(addr.address_id)} style={{ background: 'none', border: 'none', color: 'var(--color-primary)', cursor: 'pointer', fontSize: '0.85rem', fontWeight: '600', padding: 0 }}>
                                  Set as Default
                                </button>
                              )}
                              <button onClick={() => handleDeleteAddress(addr.address_id)} style={{ background: 'none', border: 'none', color: '#dc3545', cursor: 'pointer', fontSize: '0.85rem', fontWeight: '600', padding: 0, marginLeft: addr.is_default ? '0' : 'auto' }}>
                                Remove
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Add New Address Form */}
                  <div style={{ background: '#fcfcfc', padding: '2rem', borderRadius: '12px', border: '1px solid #f0f0f0' }}>
                    <h3 style={{ fontSize: '1.1rem', marginBottom: '1.5rem', color: '#555' }}>Add New Address</h3>
                    <form onSubmit={handleAddAddress}>
                      <div style={{ marginBottom: '1rem' }}>
                        <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>Full Address</label>
                        <textarea
                          value={newAddress.line}
                          onChange={(e) => setNewAddress({ ...newAddress, line: e.target.value })}
                          rows="3"
                          style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem', resize: 'vertical' }}
                          placeholder="House No, Street, City, State"
                          required
                        />
                      </div>
                      <div style={{ marginBottom: '1.5rem' }}>
                        <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>PIN Code</label>
                        <input
                          type="text"
                          value={newAddress.pin}
                          onChange={(e) => setNewAddress({ ...newAddress, pin: e.target.value })}
                          style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem' }}
                          placeholder="e.g. 110001"
                          required
                        />
                      </div>
                      <button type="submit" className="profile-save-btn" style={{ width: '100%' }} disabled={addressLoading}>
                        {addressLoading ? 'SAVING...' : 'ADD ADDRESS'}
                      </button>
                    </form>
                  </div>
                </div>
              ) : user.type === 'courier' ? (
                <div style={{ maxWidth: '600px' }}>
                  <div style={{ marginBottom: '1.5rem' }}>
                    <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#666', fontWeight: '500' }}>Current Address</label>
                    <textarea
                      name="address"
                      value={formData.address}
                      onChange={handleChange}
                      rows="4"
                      style={{ width: '100%', padding: '1rem', borderRadius: '8px', border: '1px solid #ddd', fontSize: '1rem', resize: 'vertical' }}
                      placeholder="Your delivery home base address"
                    />
                  </div>
                  <button onClick={handleSave} className="profile-save-btn">SAVE ADDRESS</button>
                </div>
              ) : (
                <p style={{ color: '#888' }}>Staff members do not have delivery addresses.</p>
              )}
            </div>
          )}

          {/* Tab Content: Orders */}
          {activeTab === 'orders' && user.type === 'customer' && (
            <div className="fade-in">
              <h2 style={{ fontSize: '1.5rem', marginBottom: '2rem', color: 'var(--color-text-main)' }}>Order History</h2>

              {loading ? (
                <p>Loading orders...</p>
              ) : orders.length > 0 ? (
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ borderBottom: '2px solid #f0f0f0', color: '#666' }}>
                      <th style={{ padding: '1rem 0', fontWeight: '500' }}>Order ID</th>
                      <th style={{ padding: '1rem 0', fontWeight: '500' }}>Date</th>
                      <th style={{ padding: '1rem 0', fontWeight: '500' }}>Amount</th>
                      <th style={{ padding: '1rem 0', fontWeight: '500' }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map(order => (
                      <tr key={order.order_id} style={{ borderBottom: '1px solid #f9f9f9' }}>
                        <td style={{ padding: '1.5rem 0', fontWeight: '600' }}>#{order.order_id}</td>
                        <td style={{ padding: '1.5rem 0', color: '#555' }}>{new Date(order.date).toLocaleDateString()}</td>
                        <td style={{ padding: '1.5rem 0', fontWeight: '500' }}>₹{order.total}</td>
                        <td style={{ padding: '1.5rem 0' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                            <span style={{
                              padding: '0.4rem 1rem',
                              borderRadius: '20px',
                              fontSize: '0.85rem',
                              background: order.status === 'Delivered' ? '#d4edda' :
                                          order.status === 'Out for Delivery' ? '#cce5ff' :
                                          order.status === 'Cancelled' ? '#f8d7da' : '#fff3cd',
                              color: order.status === 'Delivered' ? '#155724' :
                                     order.status === 'Out for Delivery' ? '#004085' :
                                     order.status === 'Cancelled' ? '#721c24' : '#856404',
                              fontWeight: '500'
                            }}>
                              {order.status}
                            </span>

                            <button
                              onClick={() => navigate(`/track-order?order_id=${order.order_id}`)}
                              style={{
                                padding: '0.3rem 0.8rem',
                                fontSize: '0.8rem',
                                color: 'var(--color-primary)',
                                background: 'none',
                                border: '1px solid var(--color-primary)',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                transition: 'all 0.2s',
                              }}
                              onMouseOver={(e) => { e.currentTarget.style.background = 'var(--color-primary)'; e.currentTarget.style.color = 'white'; }}
                              onMouseOut={(e) => { e.currentTarget.style.background = 'none'; e.currentTarget.style.color = 'var(--color-primary)'; }}
                            >
                              View Details
                            </button>

                            <button
                              onClick={() => handleReorder(order.order_id)}
                              style={{
                                padding: '0.3rem 0.8rem',
                                fontSize: '0.8rem',
                                color: '#10b981',
                                background: 'none',
                                border: '1px solid #10b981',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                transition: 'all 0.2s',
                              }}
                              onMouseOver={(e) => { e.currentTarget.style.background = '#10b981'; e.currentTarget.style.color = 'white'; }}
                              onMouseOut={(e) => { e.currentTarget.style.background = 'none'; e.currentTarget.style.color = '#10b981'; }}
                            >
                              Reorder
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div style={{ textAlign: 'center', padding: '4rem 2rem', backgroundColor: '#f9f9f9', borderRadius: '8px' }}>
                  <p style={{ color: '#666', marginBottom: '1.5rem', fontSize: '1.1rem' }}>You haven't placed any orders yet.</p>
                  <button
                    onClick={() => navigate('/products')}
                    className="btn btn-outline"
                    style={{
                      padding: '0.8rem 2rem',
                    }}
                  >
                    Start Shopping
                  </button>
                </div>
              )}


            </div>
          )}

          {/* Tab Content: Wishlist */}
          {activeTab === 'wishlist' && user.type === 'customer' && (
            <div className="fade-in">
              <h1 style={{ fontSize: '2.5rem', marginBottom: '2rem', color: 'var(--color-text-main)' }}>My Wishlist</h1>

              {wishlistLoading ? (
                <p>Loading wishlist...</p>
              ) : wishlistItems.length > 0 ? (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '2rem' }}>
                  {wishlistItems.map(item => {
                    // Image Helper Logic (simplified from Products.jsx)
                    const getWishlistImage = (product) => {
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
                      <Link to={`/product/${item.item_id}`} key={item.wishlist_id} style={{ textDecoration: 'none', color: 'inherit' }}>
                        <div className="product-card" style={{
                          backgroundColor: 'white',
                          borderRadius: 'var(--radius-md)',
                          overflow: 'hidden',
                          transition: 'all 0.3s ease',
                          boxShadow: 'var(--shadow-sm)',
                          height: '100%',
                          display: 'flex',
                          flexDirection: 'column'
                        }}
                          onMouseOver={e => {
                            e.currentTarget.style.transform = 'translateY(-8px)';
                            e.currentTarget.style.boxShadow = 'var(--shadow-lg)';
                          }}
                          onMouseOut={e => {
                            e.currentTarget.style.transform = 'translateY(0)';
                            e.currentTarget.style.boxShadow = 'var(--shadow-sm)';
                          }}
                        >
                          <div style={{ height: '300px', width: '100%' }}>
                            <img src={getWishlistImage(item)} alt={item.item_name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                          </div>
                          <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', flex: 1 }}>
                            <h3 style={{ fontSize: '1.1rem', marginBottom: '0.5rem', color: 'var(--color-text-main)', fontWeight: '600' }}>{item.item_name}</h3>
                            <div style={{ fontSize: '1rem', fontWeight: 'bold', marginBottom: '0.5rem', color: 'var(--color-text-main)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                              <span>₹{item.item_price}</span>
                              {item.item_stock === 0 && (
                                <span style={{ fontSize: '0.75rem', color: '#ef4444', fontWeight: 'bold', padding: '2px 6px', background: '#fee2e2', borderRadius: '4px' }}>Out of Stock</span>
                              )}
                            </div>
                            <p style={{ fontSize: '0.85rem', color: 'var(--color-text-muted)', display: '-webkit-box', WebkitLineClamp: '2', WebkitBoxOrient: 'vertical', overflow: 'hidden', marginBottom: '1rem' }}>
                              Sustainable, ethical, and organic. Good for you and the planet.
                            </p>
                            <div style={{ marginTop: 'auto', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                              <span style={{ color: 'var(--color-primary)', fontWeight: '500', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                                View Details &rarr;
                              </span>
                            </div>
                          </div>
                        </div>
                      </Link>
                    );
                  })}
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: '4rem 2rem', backgroundColor: '#f9f9f9', borderRadius: '8px' }}>
                  <p style={{ color: '#666', marginBottom: '1.5rem', fontSize: '1.1rem' }}>Your wishlist is empty.</p>
                  <button
                    onClick={() => navigate('/products')}
                    className="btn btn-outline"
                    style={{ padding: '0.8rem 2rem' }}
                  >
                    Discover Products
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
