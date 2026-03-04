import { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import api from '../services/api';
import { useCart } from '../context/CartContext';

export default function Login() {
  const { clearCart } = useCart();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const navigate = useNavigate();

  // Ensure any stale frontend session is cleared when landing on the login page
  useEffect(() => {
    localStorage.removeItem('user');
    // Also clear the ephemeral cart data to prevent cross-user contamination
    clearCart();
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
        // Customer
        navigate('/');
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
    <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)' }}> {/* Subtract Navbar height roughly */}

      {/* Left Side - Image/Brand */}
      <div style={{
        flex: 1,
        backgroundColor: '#f0f0f0',
        backgroundImage: 'url("https://images.unsplash.com/photo-1542601906990-24d4c16c3f6d?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80")',
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        display: 'none', // Hidden on mobile
        '@media (min-width: 768px)': { display: 'block' } // Note: Inline styles don't support media queries easily, usually handled via CSS. 
        // For simplicity in this "Inline Style" approach I'll just leave it visible on desktop-like logic via CSS if I could
      }} className="hidden-mobile"> {/* Expecting a utility class or just responsive behavior handled via CSS usually. 
                                         I'll add a style tag for this specific page responsiveness or just rely on flex wrapping */}
      </div>

      {/* Right Side - Form */}
      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
        <div style={{ width: '100%', maxWidth: '400px' }}>
          <h2 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '0.5rem' }}>Welcome Back</h2>
          <p style={{ color: '#666', marginBottom: '2rem' }}>Log in to continue your sustainable journey.</p>

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.2rem' }}>
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#555' }}>Email Address</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value.trim())}
                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd' }}
                required
              />
            </div>
            <div>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontSize: '0.9rem', color: '#555' }}>Password</label>
              <div style={{ position: 'relative' }}>
                <input
                  type={showPassword ? "text" : "password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  style={{ width: '100%', padding: '0.8rem', paddingRight: '2.5rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd' }}
                  required
                  minLength={8}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  style={{
                    position: 'absolute',
                    right: '10px',
                    top: '50%',
                    transform: 'translateY(-50%)',
                    background: 'none',
                    border: 'none',
                    cursor: 'pointer',
                    color: '#666'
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

            <button type="submit" className="btn btn-primary" style={{ marginTop: '1rem', width: '100%' }}>
              Log In
            </button>

            {error && <p style={{ color: 'red', textAlign: 'center', marginTop: '1rem' }}>{error}</p>}
          </form>

          <p style={{ textAlign: 'center', marginTop: '2rem', fontSize: '0.9rem', color: '#666' }}>
            New to EcoMart? <Link to="/register" style={{ color: 'var(--color-primary)', fontWeight: '600' }}>Create an Account</Link>
          </p>
        </div>
      </div>

      <style>{`
        @media (max-width: 768px) {
            .hidden-mobile { display: none !important; }
        }
        @media (min-width: 769px) {
            .hidden-mobile { display: block !important; }
        }
      `}</style>
    </div>
  );
}
