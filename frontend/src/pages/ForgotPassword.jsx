import { useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';

export default function ForgotPassword() {
    const [email, setEmail] = useState('');
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setMessage('');
        setError('');

        try {
            const response = await api.post('/api/forgot-password', { email });
            setMessage(response.data.message);
        } catch (err) {
            if (err.response && err.response.data && err.response.data.error) {
                setError(err.response.data.error);
            } else {
                setError('An error occurred while connecting to the server. Please try again later.');
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f9fbf9', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
            <div style={{ width: '100%', maxWidth: '450px', backgroundColor: 'white', padding: '3rem 2rem', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.05)', border: '1px solid #eee' }}>
                <h2 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '0.5rem', textAlign: 'center' }}>Forgot Password</h2>
                <p style={{ color: '#666', marginBottom: '2rem', textAlign: 'center' }}>Enter your email address to receive a password reset link.</p>

                {message && (
                    <div style={{ color: '#15803d', backgroundColor: '#dcfce7', padding: '1rem', borderRadius: '6px', textAlign: 'center', marginBottom: '1.5rem', fontSize: '0.95rem' }}>
                        {message}
                    </div>
                )}

                {error && (
                    <div style={{ color: '#dc2626', backgroundColor: '#fee2e2', padding: '1rem', borderRadius: '6px', textAlign: 'center', marginBottom: '1.5rem', fontSize: '0.95rem' }}>
                        {error}
                    </div>
                )}

                {!message && (
                    <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
                        <div>
                            <label htmlFor="email" style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Email Address</label>
                            <input
                                id="email"
                                type="email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value.trim())}
                                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                                disabled={loading}
                                required
                            />
                        </div>

                        <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '0.5rem', width: '100%', padding: '0.8rem', fontSize: '1rem', opacity: loading ? 0.7 : 1 }}>
                            {loading ? 'Sending...' : 'Send Reset Link'}
                        </button>
                    </form>
                )}

                <div style={{ textAlign: 'center', marginTop: '2rem', paddingTop: '1.5rem', borderTop: '1px solid #eee' }}>
                    <Link to="/login" style={{ color: 'var(--color-primary)', fontWeight: '600', textDecoration: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                        &larr; Back to Login
                    </Link>
                </div>
            </div>
        </div>
    );
}
