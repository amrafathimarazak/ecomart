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

    if (loading) {
        return <div style={{ textAlign: 'center', padding: '4rem' }}>Loading dashboard...</div>;
    }

    if (error) {
        return <div style={{ textAlign: 'center', padding: '4rem', color: 'red' }}>{error}</div>;
    }

    return (
        <div className="container fade-in" style={{ padding: '2rem', minHeight: '80vh' }}>
            <h1 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '2rem' }}>Courier Dashboard</h1>

            {deliveries.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '3rem', background: '#fcfcfc', borderRadius: '12px', border: '1px solid #eee' }}>
                    <h3 style={{ color: '#666' }}>No Deliveries Assigned</h3>
                    <p>You currently do not have any active delivery assignments.</p>
                </div>
            ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '1.5rem' }}>
                    {deliveries.map((delivery) => (
                        <div key={delivery.delivery_id} style={{
                            background: '#fff',
                            padding: '1.5rem',
                            borderRadius: '12px',
                            boxShadow: '0 4px 6px rgba(0,0,0,0.05)',
                            border: '1px solid #eee',
                            borderLeft: `4px solid ${delivery.delivery_status === 'Delivered' ? '#10b981' : delivery.delivery_status === 'Out for Delivery' ? '#f59e0b' : '#3b82f6'}`
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
                                <span style={{ fontWeight: 'bold', fontSize: '1.1rem' }}>Order #{delivery.cart_id}</span>
                                <span style={{
                                    padding: '0.2rem 0.6rem',
                                    borderRadius: '20px',
                                    fontSize: '0.8rem',
                                    fontWeight: '600',
                                    background: delivery.delivery_status === 'Delivered' ? '#ecfdf5' : '#eff6ff',
                                    color: delivery.delivery_status === 'Delivered' ? '#059669' : '#2563eb'
                                }}>
                                    {delivery.delivery_status}
                                </span>
                            </div>

                            <div style={{ marginBottom: '1rem' }}>
                                <p style={{ margin: '0 0 0.5rem 0', color: '#555' }}><strong>Customer:</strong> {delivery.cust_fname} {delivery.cust_lname}</p>
                                <p style={{ margin: '0 0 0.5rem 0', color: '#555' }}><strong>Phone:</strong> {delivery.cust_phone}</p>
                                <p style={{ margin: '0', color: '#555' }}><strong>Address:</strong> {delivery.delivery_address}</p>
                            </div>

                            <button
                                style={{
                                    width: '100%',
                                    padding: '0.6rem',
                                    background: '#f8fafc',
                                    border: '1px solid #cbd5e1',
                                    borderRadius: '6px',
                                    cursor: 'pointer',
                                    fontWeight: '600',
                                    color: 'var(--color-primary)'
                                }}
                                onClick={() => alert("Status updates will be implemented in the next phase!")}
                            >
                                Update Status
                            </button>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
