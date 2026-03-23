import { useState, useEffect } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

export default function CourierDashboard() {
    const [deliveries, setDeliveries] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    useEffect(() => {
        const storedUser = localStorage.getItem('user');
        if (!storedUser) {
            navigate('/login');
            return;
        }

        try {
            const userObj = JSON.parse(storedUser);
            if (userObj.type !== 'courier') {
                navigate('/');
                return;
            }

            // Fetch deliveries for this courier
            fetchDeliveries(userObj.details.courier_id);

        } catch (e) {
            navigate('/login');
        }
    }, [navigate]);

    const fetchDeliveries = async (courierId) => {
        try {
            const response = await axios.get(`http://localhost:5000/api/delivery/courier/${courierId}`, {
                withCredentials: true
            });
            setDeliveries(response.data);
        } catch (err) {
            console.error('Error fetching deliveries:', err);
            setError('Failed to fetch assigned deliveries.');
        } finally {
            setLoading(false);
        }
    };

    const handleAcceptJob = async (deliveryId) => {
        try {
            await axios.post('http://localhost:5000/api/delivery/courier/accept', { delivery_id: deliveryId }, {
                withCredentials: true
            });
            // Refresh
            const storedUser = JSON.parse(localStorage.getItem('user'));
            fetchDeliveries(storedUser.details.courier_id);
        } catch (err) {
            console.error('Error accepting job:', err);
            alert('Failed to accept job.');
        }
    };

    const handleMarkDelivered = async (deliveryId) => {
        if (!window.confirm("Mark this order as delivered?")) return;
        try {
            await axios.post('http://localhost:5000/api/delivery/courier/deliver', { delivery_id: deliveryId }, {
                withCredentials: true
            });
            // Refresh
            const storedUser = JSON.parse(localStorage.getItem('user'));
            fetchDeliveries(storedUser.details.courier_id);
        } catch (err) {
            console.error('Error marking delivered:', err);
            alert('Failed to mark delivered.');
        }
    };

    if (loading) {
        return <div style={{ textAlign: 'center', padding: '4rem' }}>Loading dashboard...</div>;
    }

    if (error) {
        return <div style={{ textAlign: 'center', padding: '4rem', color: 'red' }}>{error}</div>;
    }

    return (
        <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f8fafc' }}>
            {/* Sidebar */}
            <aside style={{
                width: '260px',
                background: '#1e3a29', // Matching --color-primary
                color: 'white',
                padding: '2rem 1rem',
                display: 'flex',
                flexDirection: 'column',
                height: 'calc(100vh - 80px)',
                position: 'sticky',
                top: '80px', // Below navbar
                left: 0,
                zIndex: 90,
                fontFamily: "'Poppins', sans-serif"
            }}>
                <div style={{ marginBottom: '2.5rem', padding: '0 0.5rem' }}>
                    <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.5)', fontWeight: '600', letterSpacing: '1px', marginBottom: '0.5rem', textTransform: 'uppercase' }}>
                        Management
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'white' }}>
                        <div style={{ width: '32px', height: '32px', background: 'rgba(255,255,255,0.1)', borderRadius: '6px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="3" y1="9" x2="21" y2="9"/>
                            </svg>
                        </div>
                        <span style={{ fontWeight: '700', fontSize: '1rem' }}>Courier Dashboard</span>
                    </div>
                </div>

                {/* Sidebar Navigation - Using div to avoid global <nav> styling conflict */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', flex: 1 }}>
                    <button 
                        onClick={() => navigate('/courier/dashboard')}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px',
                            padding: '12px 15px',
                            background: 'rgba(255,255,255,0.2)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            fontWeight: '600',
                            width: '100%',
                            textAlign: 'left',
                            cursor: 'pointer'
                        }}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <rect x="1" y="3" width="15" height="13" />
                            <polygon points="16 8 20 8 23 11 23 16 16 16 16 8" />
                            <circle cx="5.5" cy="18.5" r="2.5" />
                            <circle cx="18.5" cy="18.5" r="2.5" />
                        </svg>
                        Manage Deliveries
                    </button>
                    <button 
                        onClick={() => navigate('/profile')}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px',
                            padding: '12px 15px',
                            background: 'transparent',
                            color: 'rgba(255,255,255,0.7)',
                            border: 'none',
                            borderRadius: '8px',
                            fontWeight: '500',
                            width: '100%',
                            textAlign: 'left',
                            cursor: 'pointer',
                            transition: 'all 0.2s'
                        }}
                        onMouseOver={(e) => {
                            e.currentTarget.style.background = 'rgba(255,255,255,0.1)';
                            e.currentTarget.style.color = 'white';
                        }}
                        onMouseOut={(e) => {
                            e.currentTarget.style.background = 'transparent';
                            e.currentTarget.style.color = 'rgba(255,255,255,0.7)';
                        }}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                            <circle cx="12" cy="7" r="4" />
                        </svg>
                        Manage Profile
                    </button>
                </div>
                
                <div style={{ marginTop: 'auto', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '1.5rem' }}>
                    <button 
                        onClick={() => { localStorage.removeItem('user'); navigate('/login'); }}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px',
                            padding: '12px 15px',
                            background: 'transparent',
                            color: '#fb7185',
                            border: 'none',
                            borderRadius: '8px',
                            fontWeight: '600',
                            width: '100%',
                            textAlign: 'left',
                            cursor: 'pointer'
                        }}
                    >
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                            <polyline points="16 17 21 12 16 7" />
                            <line x1="21" y1="12" x2="9" y2="12" />
                        </svg>
                        Logout
                    </button>
                </div>
            </aside>

            {/* Main Content */}
            <main style={{ flex: 1, padding: '2.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2.5rem' }}>
                    <div>
                        <h1 style={{ fontSize: '2rem', color: 'var(--color-primary)', margin: 0 }}>Courier Dashboard</h1>
                        <p style={{ color: '#666', marginTop: '0.5rem' }}>Manage your active delivery assignments</p>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                        <span style={{ fontSize: '0.9rem', color: '#888' }}>Total Deliveries</span>
                        <h3 style={{ margin: 0, color: 'var(--color-primary)' }}>{deliveries.length}</h3>
                    </div>
                </div>

                {deliveries.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '5rem 2rem', background: '#fff', borderRadius: '16px', border: '1px solid #eee', boxShadow: '0 4px 15px rgba(0,0,0,0.02)' }}>
                        <div style={{ fontSize: '3rem', marginBottom: '1.5rem' }}>🚚</div>
                        <h3 style={{ color: '#333', marginBottom: '1rem' }}>No Deliveries Assigned</h3>
                        <p style={{ color: '#666', maxWidth: '400px', margin: '0 auto' }}>You currently do not have any active delivery assignments. New jobs will appear here as they are assigned.</p>
                    </div>
                ) : (
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(380px, 1fr))', gap: '2rem' }}>
                        {deliveries.map((delivery) => (
                            <div key={delivery.delivery_id} style={{
                                background: '#fff',
                                padding: '2rem',
                                borderRadius: '16px',
                                boxShadow: '0 8px 30px rgba(0,0,0,0.04)',
                                border: '1px solid #f0f0f0',
                                transition: 'transform 0.2s ease',
                                borderTop: `6px solid ${delivery.delivery_status === 'Delivered' ? '#10b981' : delivery.delivery_status === 'Out for Delivery' ? '#f59e0b' : '#3b82f6'}`
                            }}
                            onMouseOver={e => e.currentTarget.style.transform = 'translateY(-5px)'}
                            onMouseOut={e => e.currentTarget.style.transform = 'translateY(0)'}
                            >
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem', alignItems: 'center' }}>
                                    <span style={{ fontWeight: '700', fontSize: '1.2rem', color: '#333' }}>Order #{delivery.cart_id}</span>
                                    <span style={{
                                        padding: '0.4rem 0.8rem',
                                        borderRadius: '20px',
                                        fontSize: '0.8rem',
                                        fontWeight: '700',
                                        textTransform: 'uppercase',
                                        letterSpacing: '0.5px',
                                        background: delivery.delivery_status === 'Delivered' ? '#d1fae5' : '#eff6ff',
                                        color: delivery.delivery_status === 'Delivered' ? '#065f46' : '#2563eb'
                                    }}>
                                        {delivery.delivery_status}
                                    </span>
                                </div>

                                <div style={{ marginBottom: '2rem', display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#888" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
                                        <span style={{ color: '#444' }}><strong>Customer:</strong> {delivery.cust_fname} {delivery.cust_lname}</span>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#888" strokeWidth="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
                                        <span style={{ color: '#444' }}><strong>Phone:</strong> {delivery.cust_phone}</span>
                                    </div>
                                    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
                                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#888" strokeWidth="2" style={{ marginTop: '3px' }}><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
                                        <span style={{ color: '#444', lineHeight: '1.4' }}><strong>Address:</strong> {delivery.delivery_address}</span>
                                    </div>
                                </div>

                                {delivery.delivery_status === 'Assigned' && (
                                    <button
                                        style={{
                                            width: '100%',
                                            padding: '1rem',
                                            background: 'linear-gradient(135deg, #f59e0b, #d97706)',
                                            border: 'none',
                                            borderRadius: '10px',
                                            cursor: 'pointer',
                                            fontWeight: '700',
                                            color: 'white',
                                            fontSize: '1rem',
                                            boxShadow: '0 4px 12px rgba(245, 158, 11, 0.2)',
                                            transition: 'transform 0.1s'
                                        }}
                                        onClick={(e) => { e.currentTarget.style.transform = 'scale(0.98)'; handleAcceptJob(delivery.delivery_id); }}
                                    >
                                        Accept Job
                                    </button>
                                )}

                                {delivery.delivery_status === 'Accepted' && (
                                    <button
                                        style={{
                                            width: '100%',
                                            padding: '1rem',
                                            background: 'linear-gradient(135deg, #10b981, #059669)',
                                            border: 'none',
                                            borderRadius: '10px',
                                            cursor: 'pointer',
                                            fontWeight: '700',
                                            color: 'white',
                                            fontSize: '1rem',
                                            boxShadow: '0 4px 12px rgba(16, 185, 129, 0.2)',
                                            transition: 'transform 0.1s'
                                        }}
                                        onClick={(e) => { e.currentTarget.style.transform = 'scale(0.98)'; handleMarkDelivered(delivery.delivery_id); }}
                                    >
                                        Mark Delivered ✓
                                    </button>
                                )}
                            </div>
                        ))}
                    </div>
                )}
            </main>
        </div>
    );
}
