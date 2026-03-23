import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import api from '../services/api';

export default function Register() {
  const [formData, setFormData] = useState({
    firstName: '',
    lastName: '',
    email: '',
    password: '',
    phone: '',
    address: '',
    pin: ''
  });
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const navigate = useNavigate();

  const [agreed, setAgreed] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!agreed) {
      setError('You must accept the Terms of Service.');
      return;
    }

    try {
      const response = await api.post('/api/register', formData);
      console.log('Register Success:', response.data);
      navigate('/login');
    } catch (err) {
      console.error('Register Error:', err);
      setError(err.response?.data?.error || 'Registration failed. Please try again.');
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: 'calc(100vh - 80px)', backgroundColor: '#f9fbf9', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>

      {/* Centered Form Container */}
      <div style={{ width: '100%', maxWidth: '500px', backgroundColor: 'white', padding: '3rem 2rem', borderRadius: '12px', boxShadow: '0 8px 30px rgba(0,0,0,0.05)', border: '1px solid #eee' }}>
        <h2 style={{ fontSize: '2rem', color: 'var(--color-primary)', marginBottom: '0.5rem', textAlign: 'center' }}>Join the Tribe</h2>
        <p style={{ color: '#666', marginBottom: '2rem', textAlign: 'center' }}>Create an account to track orders and more.</p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>First Name</label>
              <input
                type="text"
                value={formData.firstName}
                onChange={(e) => setFormData({ ...formData, firstName: e.target.value.replace(/[^A-Za-z\s]/g, '') })}
                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                required
              />
            </div>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Last Name</label>
              <input
                type="text"
                value={formData.lastName}
                onChange={(e) => setFormData({ ...formData, lastName: e.target.value.replace(/[^A-Za-z\s]/g, '') })}
                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                required
              />
            </div>
          </div>

          <div>
            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Email Address</label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value.trim() })}
              style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
              onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
              onBlur={(e) => e.target.style.borderColor = '#ddd'}
              required
            />
          </div>

          <div>
            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Phone Number</label>
            <input
              type="tel"
              value={formData.phone}
              onChange={(e) => setFormData({ ...formData, phone: e.target.value.replace(/\D/g, '').slice(0, 10) })}
              style={{ width: '100%', padding: '0.8rem 1rem', borderRadius: '6px', border: '1px solid #ddd', fontSize: '1rem', backgroundColor: '#f9fafb' }}
              placeholder="Enter your 10-digit phone number"
              required
              minLength="10"
              maxLength="10"
              pattern="[0-9]{10}"
              title="10-digit phone number"
            />
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <div style={{ flex: 2 }}>
              <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Address</label>
              <input
                type="text"
                value={formData.address}
                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                required
                minLength={5}
              />
            </div>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Pin Code</label>
              <input
                type="text"
                value={formData.pin}
                onChange={(e) => setFormData({ ...formData, pin: e.target.value.replace(/\\D/g, '').slice(0, 6) })}
                style={{ width: '100%', padding: '0.8rem', borderRadius: 'var(--radius-sm)', border: '1px solid #ddd', outline: 'none' }}
                onFocus={(e) => e.target.style.borderColor = 'var(--color-primary)'}
                onBlur={(e) => e.target.style.borderColor = '#ddd'}
                required
                minLength={5}
                maxLength={6}
                pattern="[0-9]{5,6}"
                title="5 or 6 digit PIN code"
              />
            </div>
          </div>

          <div>
            <label style={{ display: 'block', marginBottom: '0.3rem', fontSize: '0.9rem', color: '#555', fontWeight: '500' }}>Password</label>
            <div style={{ position: 'relative' }}>
              <input
                type={showPassword ? "text" : "password"}
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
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
            <p style={{ fontSize: '0.75rem', color: '#888', marginTop: '0.3rem' }}>Min. 8 characters</p>
          </div>

          <div style={{ marginTop: '0.5rem' }}>
            <label style={{ display: 'flex', alignItems: 'flex-start', gap: '0.5rem', cursor: 'pointer', fontSize: '0.85rem', color: '#666' }}>
              <input
                type="checkbox"
                checked={agreed}
                onChange={(e) => setAgreed(e.target.checked)}
                style={{ marginTop: '0.2rem' }}
              />
              <span>I accept the <Link to="/terms" style={{ color: 'var(--color-primary)' }}>Terms of Service</Link> and <Link to="/privacy" style={{ color: 'var(--color-primary)' }}>Privacy Policy</Link>.</span>
            </label>
          </div>

          {error && <div style={{ color: '#dc2626', backgroundColor: '#fee2e2', padding: '0.8rem', borderRadius: '6px', textAlign: 'center', marginTop: '0.5rem', fontSize: '0.9rem' }}>{error}</div>}

          <button
            type="submit"
            className="btn btn-primary"
            disabled={!agreed}
            style={{
              marginTop: '1rem',
              width: '100%',
              padding: '0.8rem',
              fontSize: '1rem',
              opacity: agreed ? 1 : 0.6,
              cursor: agreed ? 'pointer' : 'not-allowed'
            }}
          >
            Create Account
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: '2rem', fontSize: '0.9rem', color: '#666', borderTop: '1px solid #eee', paddingTop: '1.5rem' }}>
          Already have an account? <Link to="/login" style={{ color: 'var(--color-primary)', fontWeight: '600' }}>Log In</Link>
        </p>
      </div>

    </div>
  );
}
