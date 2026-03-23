import { useState } from 'react';
import { useNavigate, useSearchParams, Link } from 'react-router-dom';
import api from '../services/api';

export default function ResetPassword() {
    const [searchParams] = useSearchParams();
    const token = searchParams.get('token');
    const navigate = useNavigate();

    const [newPassword, setNewPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');
    const [showPassword, setShowPassword] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setMessage('');

        if (!token) {
            setError('Invalid or missing reset token.');
            return;
        }

        if (newPassword !== confirmPassword) {
            setError("Passwords don't match.");
            return;
        }

        setLoading(true);

        try {
            const response = await api.post('/api/reset-password', { token, new_password: newPassword });
            setMessage(response.data.message);
            // Optional: Auto-redirect to login after short delay
            setTimeout(() => navigate('/login'), 5000);
        } catch (err) {
            if (err.response && err.response.data && err.response.data.error) {
                setError(err.response.data.error);
            } else {
                setError('An error occurred. The token might have expired.');
            }
        } finally {
            setLoading(false);
        }
    };

    if (!token) {
        return (
            <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f9fbf9', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
                <div style={{ width: '100%', maxWidth: '450px', backgroundColor: 'white', padding: '3rem 2rem', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.05)', border: '1px solid #eee', textAlign: 'center' }}>
                    <h2 style={{ fontSize: '1.5rem', color: '#dc2626', marginBottom: '1rem' }}>Invalid Request</h2>
                    <p style={{ color: '#666', marginBottom: '2rem' }}>No password reset token was provided in the link.</p>
                    <Link to="/forgot-password" className="btn btn-primary" style={{ display: 'inline-block' }}>Request a new link</Link>
                </div>
            </div>
        );
    }

    return (
        <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f9fbf9', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
            <div style={{ width: '100%', maxWidth: '450px', backgroundColor: 'white', padding: '3rem 2rem', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.05)', border: '1px solid #eee' }}>
                <h2 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '0.5rem', textAlign: 'center' }}>Reset Password</h2>
                <p style={{ color: '#666', marginBottom: '2rem', textAlign: 'center' }}>Please enter your new password below.</p>

                {message && (
                    <div style={{ color: '#15803d', backgroundColor: '#dcfce7', padding: '1rem', borderRadius: '6px', textAlign: 'center', marginBottom: '1.5rem', fontSize: '0.95rem' }}>
                        {message}
                        <div style={{ marginTop: '1rem', fontSize: '0.9rem' }}>
                            Automatically redirecting to login...
                        </div>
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
                            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>New Password</label>
                            <div style={{ position: 'relative' }}>
                                <input
                                    type={showPassword ? "text" : "password"}
                                    value={newPassword}
                                    onChange={(e) => setNewPassword(e.target.value)}
                                    style={{ width: '100%', padding: '0.8rem', paddingRight: '2.5rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                                    onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                                    onBlur={(e) => e.target.style.borderColor = '#ddd'}
                                    required
                                    minLength={8}
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    style={{
                                        position: 'absolute', right: '10px', top: '50%', transform: 'translateY(-50%)',
                                        background: 'none', border: 'none', cursor: 'pointer', color: '#666'
                                    }}
                                >
                                    {showPassword ? '👁️' : '👁️‍🗨️'}
                                </button>
                            </div>
                        </div>

                        <div>
                            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Confirm New Password</label>
                            <input
                                type={showPassword ? "text" : "password"}
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                                required
                                minLength={8}
                            />
                        </div>

                        <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '1rem', width: '100%', padding: '0.8rem', fontSize: '1rem', opacity: loading ? 0.7 : 1 }}>
                            {loading ? 'Resetting...' : 'Reset Password'}
                        </button>
                    </form>
                )}
            </div>
        </div>
    );
}
