import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { useCart } from '../context/CartContext';
import logo from '../assets/logo.png';

export default function Navbar() {
    const [user, setUser] = useState(null);
    const [showSearch, setShowSearch] = useState(false);
    const navigate = useNavigate();
    const location = useLocation();
    const { cartCount, loadCart } = useCart();

    useEffect(() => {
        const storedUser = localStorage.getItem('user');
        if (storedUser) {
            setUser(JSON.parse(storedUser));
        } else {
            setUser(null);
        }
    }, [location]);

    const handleLogout = () => {
        localStorage.removeItem('user');
        loadCart(); // Load the 'cart_guest' now that the user is gone
        setUser(null);
        navigate('/login');
    };

    return (
        <nav className="glass-panel" style={{ position: 'sticky', top: 0, zIndex: 1000 }}>
            <div className="container" style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', alignItems: 'center', height: '80px' }}>
                {/* Logo */}
                <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '12px', justifySelf: 'start' }}>
                    {/* Custom Eco Cart SVG Logo */}
                    <div style={{ width: '45px', height: '45px', color: 'var(--color-primary)' }}>
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6" />
                            <circle cx="10" cy="21" r="1" fill="currentColor" stroke="none" />
                            <circle cx="20" cy="21" r="1" fill="currentColor" stroke="none" />
                            {/* Leaf accent */}
                            <path d="M16.5 4a3.5 3.5 0 0 1 3.2 2.1c.2-1.4-1.2-2.1-1.2-2.1S18 2 16.5 2 13.5 4 13.5 4s.5 2 3 0z" fill="var(--color-secondary)" stroke="none" />
                        </svg>
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column' }}>
                        <span style={{ fontSize: '1.4rem', fontWeight: '800', color: 'var(--color-primary)', letterSpacing: '-0.5px', lineHeight: '1' }}>
                            ECOMART
                        </span>
                        <span style={{ fontSize: '0.65rem', color: 'var(--color-text-muted)', letterSpacing: '0.5px' }}>
                            The Sustainable Online MarketPlace
                        </span>
                    </div>
                </Link>

                {/* Desktop Menu */}
                <div style={{ display: 'flex', gap: '2.5rem', alignItems: 'center', justifySelf: 'center' }}>
                    <Link to="/" style={{ fontWeight: '500', fontSize: '0.95rem' }}>Home</Link>
                    <Link to="/products" style={{ fontWeight: '500', fontSize: '0.95rem' }}>Shop</Link>
                    <Link to="/about" style={{ fontWeight: '500', fontSize: '0.95rem' }}>Our Mission</Link>
                    <Link to="/contact" style={{ fontWeight: '500', fontSize: '0.95rem' }}>Contact</Link>
                </div>

                {/* Icons / Actions */}
                <div style={{ display: 'flex', gap: '1.2rem', alignItems: 'center', justifySelf: 'end' }}>
                    {/* Search Icon & Input */}
                    <div style={{ position: 'relative', display: 'flex', alignItems: 'center' }}>
                        {showSearch && (
                            <input
                                type="text"
                                placeholder="Search products..."
                                style={{
                                    border: '1px solid #ddd',
                                    borderRadius: '20px',
                                    padding: '5px 15px',
                                    outline: 'none',
                                    marginRight: '10px',
                                    fontSize: '0.9rem',
                                    width: '200px'
                                }}
                                onKeyDown={(e) => {
                                    if (e.key === 'Enter') {
                                        navigate(`/products?search=${e.target.value}`);
                                        setShowSearch(false);
                                    }
                                }}
                            />
                        )}
                        <button
                            onClick={() => setShowSearch(!showSearch)}
                            style={{ color: 'var(--color-primary)', display: 'flex', background: 'none', border: 'none', cursor: 'pointer' }}
                            title="Search">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                                <circle cx="11" cy="11" r="8"></circle>
                                <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                            </svg>
                        </button>
                    </div>

                    {/* Admin Dashboard */}
                    {user && user.type === 'admin' && (
                        <a href="http://localhost:5000/admin/dashboard" style={{ color: '#0ea5e9', display: 'flex', alignItems: 'center', fontWeight: '600', fontSize: '0.9rem', marginRight: '10px' }} title="Admin Dashboard">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '5px' }}>
                                <rect x="3" y="3" width="7" height="7"></rect>
                                <rect x="14" y="3" width="7" height="7"></rect>
                                <rect x="14" y="14" width="7" height="7"></rect>
                                <rect x="3" y="14" width="7" height="7"></rect>
                            </svg>
                            Admin
                        </a>
                    )}

                    {/* Courier Dashboard */}
                    {user && user.type === 'courier' && (
                        <Link to="/courier/dashboard" style={{ color: '#f59e0b', display: 'flex', alignItems: 'center', fontWeight: '600', fontSize: '0.9rem', marginRight: '10px' }} title="Courier Dashboard">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '5px' }}>
                                <rect x="1" y="3" width="15" height="13"></rect>
                                <polygon points="16 8 20 8 23 11 23 16 16 16 16 8"></polygon>
                                <circle cx="5.5" cy="18.5" r="2.5"></circle>
                                <circle cx="18.5" cy="18.5" r="2.5"></circle>
                            </svg>
                            Deliveries
                        </Link>
                    )}

                    {/* User Icon (Profile/Login) - Only for customers or non-logged in */}
                    {(!user || user.type === 'customer') && (
                        <Link to={user ? "/profile" : "/login"} style={{ color: 'var(--color-primary)', display: 'flex' }} title={user ? "Profile" : "Login"}>
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                                <circle cx="12" cy="7" r="4"></circle>
                            </svg>
                        </Link>
                    )}

                    {/* Wishlist Icon - Only for customers */}
                    {(!user || user.type === 'customer') && (
                        <Link to="/profile?tab=wishlist" style={{ color: 'var(--color-primary)', display: 'flex' }} title="Wishlist">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                            </svg>
                        </Link>
                    )}

                    {/* Bag/Cart Icon - Only for customers */}
                    {(!user || user.type === 'customer') && (
                        <Link to="/cart" style={{ color: 'var(--color-primary)', display: 'flex', alignItems: 'center', position: 'relative' }}>
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                                <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                                <line x1="3" y1="6" x2="21" y2="6"></line>
                                <path d="M16 10a4 4 0 0 1-8 0"></path>
                            </svg>
                            {cartCount > 0 && (
                                <span style={{
                                    position: 'absolute',
                                    top: '-5px',
                                    right: '-8px',
                                    backgroundColor: 'var(--color-secondary)',
                                    color: 'white',
                                    fontSize: '0.7rem',
                                    fontWeight: 'bold',
                                    width: '18px',
                                    height: '18px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    borderRadius: '50%'
                                }}>{cartCount}</span>
                            )}
                        </Link>
                    )}

                    {/* Logout option for all logged-in users right in the navbar */}
                    {user && (
                        <button onClick={handleLogout} style={{ background: 'none', border: 'none', color: '#ef4444', fontWeight: '600', cursor: 'pointer', marginLeft: '10px' }}>
                            Logout
                        </button>
                    )}
                </div>
            </div>
        </nav>
    );
}