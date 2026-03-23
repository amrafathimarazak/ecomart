import { useState, useEffect } from 'react';
import { useNavigate, Link, useLocation } from 'react-router-dom';
import api from '../services/api';
import { useCart } from '../context/CartContext';

export default function Login() {
  const { loadCart } = useCart();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  // Handle URL query parameters for messages
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    if (params.get('logout') === '1') {
      setSuccessMessage('You have been successfully logged out.');
    } else if (params.get('success') === '1') {
      setSuccessMessage('Success!');
    }
  }, [location]);

  // Auto-dismiss messages after 4 seconds
  useEffect(() => {
    if (successMessage || error) {
      const timer = setTimeout(() => {
        setSuccessMessage('');
        setError('');
      }, 4000);
      return () => clearTimeout(timer);
    }
  }, [successMessage, error]);

  // Ensure any stale frontend session is cleared when landing on the login page
  useEffect(() => {
    localStorage.removeItem('user');
    // Also clear the ephemeral cart data to prevent cross-user contamination, 
    // by triggering loadCart without a user, which loads 'cart_guest'
    loadCart();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const response = await api.post('/api/login', { email, password });
      console.log('Login Success:', response.data);

      const user = response.data.user;
      const bridgeToken = response.data.bridge_token;
      localStorage.setItem('user', JSON.stringify(user));

      if (user.type === 'admin' || user.type === 'staff' || user.type === 'courier') {
        // Redirect through session bridge so Flask can establish a same-origin session cookie
        const bridgeUrl = `http://localhost:5000/auth/session-bridge?login_id=${user.id}&type=${user.type}&token=${bridgeToken}`;
        window.location.href = bridgeUrl;
      } else {
        // Customer - Load their specific cart
        loadCart();
        navigate('/?login_success=1');
      }
    } catch (err) {
      console.error('Login Error:', err);
      if (!err.response) {
        setError('Cannot connect to server. Please ensure the backend is running.');
      } else {
        // DEBUGGING: Show full response details
        const status = err.response.status;
        const data = JSON.stringify(err.response.data);
        setError(`Login failed (Status ${status}): ${data}`);
      }
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f9fbf9', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>

      {/* Centered Form Container */}
      <div style={{ width: '100%', maxWidth: '450px', backgroundColor: 'white', padding: '3rem 2rem', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.05)', border: '1px solid #eee' }}>
        
        {/* Toast Messages */}
        {successMessage && (
          <div style={{ padding: '0.8rem', backgroundColor: '#d1fae5', color: '#065f46', borderRadius: '6px', textAlign: 'center', marginBottom: '1.5rem', fontSize: '0.95rem', fontWeight: '500' }}>
            {successMessage}
          </div>
        )}
        {error && (
          <div style={{ padding: '0.8rem', backgroundColor: '#fee2e2', color: '#dc2626', borderRadius: '6px', textAlign: 'center', marginBottom: '1.5rem', fontSize: '0.95rem', fontWeight: '500' }}>
            {error}
          </div>
        )}

        <h2 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '0.5rem', textAlign: 'center' }}>Welcome Back</h2>
        <p style={{ color: '#666', marginBottom: '2rem', textAlign: 'center' }}>Log in to continue your sustainable journey.</p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
          <div>
            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Email Address</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value.trim())}
              style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
              onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
              onBlur={(e) => e.target.style.borderColor = '#ddd'}
              required
            />
          </div>
          <div>
            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Password</label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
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

          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', cursor: 'pointer' }}>
              <input type="checkbox" /> Remember me
            </label>
            <Link to="/forgot-password" style={{ color: 'var(--color-primary)' }}>Forgot Password?</Link>
          </div>

          <button type="submit" className="btn btn-primary" style={{ marginTop: '1rem', width: '100%', padding: '0.8rem', fontSize: '1rem' }}>
            Log In
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: '2rem', fontSize: '0.9rem', color: '#666', borderTop: '1px solid #eee', paddingTop: '1.5rem' }}>
          New to EcoMart? <Link to="/register" style={{ color: 'var(--color-primary)', fontWeight: '600' }}>Create an Account</Link>
        </p>
      </div>

    </div>
  );
}
