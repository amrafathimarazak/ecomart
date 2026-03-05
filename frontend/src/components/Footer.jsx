import { Link, useNavigate } from 'react-router-dom';
import { useState } from 'react';

export default function Footer() {
    const navigate = useNavigate();
    const [email, setEmail] = useState('');

    return (
        <footer style={{ backgroundColor: 'var(--color-bg-footer)', color: 'var(--color-text-light)', padding: '4rem 0 2rem' }}>
            <div className="container" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '3rem' }}>

                {/* Column 1: Brand */}
                <div>
                    <h3 style={{ fontSize: '1.5rem', marginBottom: '1rem', color: 'var(--color-accent)' }}>ECOMART - The Sustainable Online Marketplace</h3>
                    <p style={{ color: '#aaa', fontSize: '0.9rem', maxWidth: '300px' }}>
                        Making sustainable shopping standard. We curate the best eco-friendly products so you can shop with your values.
                    </p>
                </div>

                {/* Column 2: Shop */}
                <div>
                    <h4 style={{ fontSize: '1.1rem', marginBottom: '1.2rem', fontWeight: '600' }}>Shop</h4>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                        <Link to="/products?category=3" style={{ color: '#ccc' }}>Personal Care</Link>
                        <Link to="/products?category=1" style={{ color: '#ccc' }}>Home & Kitchen</Link>
                        <Link to="/products?category=2" style={{ color: '#ccc' }}>Cleaning</Link>
                        <Link to="/products?category=4" style={{ color: '#ccc' }}>Hair Care</Link>
                        <Link to="/products?category=5" style={{ color: '#ccc' }}>Clean Beauty</Link>
                        <Link to="/products?category=6" style={{ color: '#ccc' }}>Kids</Link>
                        <Link to="/products?category=7" style={{ color: '#ccc' }}>Zero Waste</Link>
                    </div>
                </div>

                {/* Column 3: Company */}
                <div>
                    <h4 style={{ fontSize: '1.1rem', marginBottom: '1.2rem', fontWeight: '600' }}>Company</h4>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                        <Link to="/about" style={{ color: '#ccc' }}>About Us</Link>
                        <Link to="/about" style={{ color: '#ccc' }}>Our Mission</Link>
                        <Link to="/contact" style={{ color: '#ccc' }}>Contact</Link>
                        <Link to="/faq" style={{ color: '#ccc' }}>FAQs</Link>
                    </div>
                </div>

                {/* Column 4: Newsletter */}
                <div>
                    <h4 style={{ fontSize: '1.1rem', marginBottom: '1.2rem', fontWeight: '600' }}>Join the Movement</h4>
                    <p style={{ color: '#aaa', fontSize: '0.9rem', marginBottom: '1rem' }}>
                        Sign up for updates on new products and eco-tips.
                    </p>
                    <form style={{ display: 'flex' }} onSubmit={(e) => { e.preventDefault(); if (email) navigate('/eco-tips'); setEmail(''); window.scrollTo(0, 0); }}>
                        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required placeholder="Your email" style={{ padding: '0.8rem', border: 'none', borderRadius: '4px 0 0 4px', width: '100%', outline: 'none', color: '#333' }} />
                        <button type="submit" style={{ backgroundColor: 'var(--color-primary)', border: 'none', cursor: 'pointer', color: 'white', padding: '0.8rem 1.2rem', borderRadius: '0 4px 4px 0', fontWeight: 'bold' }}>Join</button>
                    </form>
                </div>

            </div>

            <div className="container" style={{ marginTop: '4rem', paddingTop: '2rem', borderTop: '1px solid #333', textAlign: 'center', color: '#666', fontSize: '0.85rem' }}>
                &copy; {new Date().getFullYear()} EcoMart. Sustainably built.
            </div>
        </footer>
    );
}
