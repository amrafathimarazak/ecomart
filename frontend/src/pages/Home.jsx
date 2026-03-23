import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useState, useEffect } from 'react';
import api from '../services/api';

import valWood from '../assets/value-wood.png';
import valPackaging from '../assets/value-packaging.jpg';
import valPersonalCare from '../assets/value-personal-care.jpg';
import valBiodegradable from '../assets/value-biodegradable.jpg';
import heroBg from '../assets/eco-pattern.jpg';
import catHairCare from '../assets/category-hair-care.jpg';
import catPersonalCare from '../assets/category-personal-care.jpg';
import catKids from '../assets/category-kids.jpg';
import catCleanBeauty from '../assets/category-clean-beauty.jpg';
import catCleaning from '../assets/category-cleaning.jpg';
import catHomeKitchen from '../assets/category-home-kitchen.jpg';

import heroBg1 from '../assets/hero-final-1.png';
import heroBg2 from '../assets/hero-final-2.jpg';
import heroBg3 from '../assets/hero-final-3.jpg';

export default function Home() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [currentSlide, setCurrentSlide] = useState(0);
  const [email, setEmail] = useState('');
  const [toastMessage, setToastMessage] = useState('');
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    if (params.get('login_success') === '1') {
      setToastMessage('Successfully logged in. Welcome back!');
      
      // Remove query param without refreshing page to prevent re-triggering
      window.history.replaceState({}, document.title, window.location.pathname);
    }
  }, [location]);

  useEffect(() => {
    if (toastMessage) {
      const timer = setTimeout(() => setToastMessage(''), 4000);
      return () => clearTimeout(timer);
    }
  }, [toastMessage]);

  const heroImages = [
    heroBg1,
    heroBg2,
    heroBg3
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % heroImages.length);
    }, 3000); // Change every 3 seconds
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const response = await api.get('/api/categories');
        if (Array.isArray(response.data)) {
          setCategories(response.data);
        }
      } catch (error) {
        console.error('Error fetching categories:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchCategories();
  }, []);

  // Helper to get image based on category name
  const getCategoryImage = (catName) => {
    if (!catName) return "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    const name = catName.toLowerCase();
    if (name.includes('waste')) return "https://images.unsplash.com/photo-1530587191325-3db32d826c18?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    if (name.includes('clothing') || name.includes('fashion')) return "https://images.unsplash.com/photo-1523381210434-271e8be1f52b?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    if (name.includes('home')) return "https://images.unsplash.com/photo-1596468138838-70668f770143?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    return "https://images.unsplash.com/photo-1472214103451-9374bd1c798e?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
  };

  return (
    <div className="fade-in" style={{ position: 'relative' }}>
      {toastMessage && (
        <div style={{
          position: 'fixed',
          top: '20px',
          right: '20px',
          backgroundColor: '#d1fae5',
          color: '#065f46',
          padding: '1rem 1.5rem',
          borderRadius: '8px',
          boxShadow: '0 4px 15px rgba(0,0,0,0.1)',
          zIndex: 9999,
          fontWeight: '500',
          animation: 'slideInRight 0.3s ease-out'
        }}>
          {toastMessage}
        </div>
      )}

      {/* Hero Section */}
      <section style={{
        position: 'relative',
        height: '90vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
        textAlign: 'center',
        padding: '0 20px',
        overflow: 'hidden'
      }}>
        {/* Carousel Background Images */}
        {heroImages.map((img, index) => (
          <div key={index} style={{
            position: 'absolute', inset: 0,
            backgroundImage: `url(${img})`,
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            opacity: currentSlide === index ? 1 : 0,
            transition: 'opacity 1.5s ease-in-out',
            filter: 'brightness(0.85)',
            zIndex: 0
          }}></div>
        ))}

        {/* Gradient Overlay */}
        <div style={{
          position: 'absolute', inset: 0,
          background: 'linear-gradient(to bottom, rgba(30, 58, 41, 0.7), rgba(30, 58, 41, 0.5))',
          zIndex: 1
        }}></div>

        <div className="container" style={{ position: 'relative', zIndex: 2, maxWidth: '1000px' }}>
          <span className="fade-in" style={{
            display: 'block',
            marginBottom: '1rem',
            textTransform: 'uppercase',
            letterSpacing: '4px',
            fontSize: '0.9rem',
            fontWeight: '600',
            color: '#e6dfd3' // Accent color
          }}>
            Welcome to Ecomart
          </span>
          <h1 className="fade-in" style={{
            fontFamily: 'var(--font-heading)',
            fontSize: 'clamp(3.5rem, 6vw, 5.5rem)',
            fontWeight: '700',
            marginBottom: '1.5rem',
            lineHeight: '1.1',
            letterSpacing: '-1px',
            textShadow: '0 4px 20px rgba(0,0,0,0.2)',
            color: 'white'
          }}>
            Sustainable Living<br />Made Simple
          </h1>
          <p className="fade-in" style={{
            fontSize: 'clamp(1.2rem, 2vw, 1.5rem)',
            marginBottom: '3rem',
            fontWeight: '400',
            maxWidth: '700px',
            marginInline: 'auto',
            color: '#f9f9f9',
            fontFamily: 'var(--font-heading)',
            fontStyle: 'italic',
            animationDelay: '0.2s'
          }}>
            Curated products that are good for you and the planet. Join the movement towards a zero-waste lifestyle.
          </p>
          <div className="fade-in" style={{ display: 'flex', gap: '1.5rem', justifyContent: 'center', flexWrap: 'wrap', animationDelay: '0.4s' }}>
            <Link to="/products" className="btn" style={{
              backgroundColor: '#ffffff',
              color: '#1e3a29',
              padding: '1.2rem 3rem',
              fontSize: '1rem',
              boxShadow: '0 10px 25px rgba(0,0,0,0.2)'
            }}>
              Shop Collection
            </Link>
            <Link to="/about" className="btn" style={{
              backgroundColor: 'rgba(255,255,255,0.1)',
              backdropFilter: 'blur(10px)',
              border: '1px solid rgba(255,255,255,0.3)',
              color: 'white',
              padding: '1.2rem 3rem',
              fontSize: '1rem'
            }}>
              Our Mission
            </Link>
          </div>
        </div>
      </section>

      {/* Values Banner */}
      <section style={{ padding: '6rem 0', backgroundColor: '#fff' }}>
        <div className="container">
          <div style={{ marginBottom: '4rem', textAlign: 'center' }}>
            <span style={{ color: 'var(--color-primary)', textTransform: 'uppercase', letterSpacing: '2px', fontSize: '0.85rem', fontWeight: 'bold' }}>Why Choose Us</span>
            <h2 style={{ fontSize: '2.5rem', marginTop: '0.5rem', color: 'var(--color-text-main)' }}>Conscious Consumption</h2>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '3rem', textAlign: 'center' }}>
            {[
              { img: valWood, title: 'Sustainable Kitchen', desc: 'Hand-carved wooden essentials built to last generation.' },
              { img: valPersonalCare, title: 'Personal Care', desc: 'Natural ingredients that nourish your skin without toxins.' },
              { img: valPackaging, title: 'Plastic-Free', desc: 'All packaging is compostable or recyclable.' },
              { img: valBiodegradable, title: 'Biodegradable', desc: 'Materials that naturally break down back into the earth.' }
            ].map((item, i) => (
              <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                <div style={{ width: '100%', height: '320px', overflow: 'hidden', borderRadius: 'var(--radius-lg)', marginBottom: '1.5rem', boxShadow: 'var(--shadow-md)' }}>
                  <img src={item.img} alt={item.title} style={{ width: '100%', height: '100%', objectFit: 'cover', transition: 'transform 0.5s' }}
                    onMouseOver={e => e.currentTarget.style.transform = 'scale(1.05)'}
                    onMouseOut={e => e.currentTarget.style.transform = 'scale(1)'}
                  />
                </div>
                <h3 style={{ fontSize: '1.4rem', fontWeight: '600', color: 'var(--color-primary)', marginBottom: '0.5rem' }}>{item.title}</h3>
                <p style={{ color: 'var(--color-text-muted)', lineHeight: '1.6', fontSize: '0.95rem', maxWidth: '280px' }}>{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Categories Carousel */}
      <section className="container" style={{ padding: '6rem 0', position: 'relative' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'end', marginBottom: '2rem', padding: '0 2rem' }}>
          <h2 style={{ fontSize: '2.5rem', color: 'var(--color-text-main)', marginBottom: 0 }}>Shop by Category</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '5px', position: 'absolute', right: '2rem', top: '50%', transform: 'translateY(-50%)', zIndex: 10 }}>
            <button
              onClick={() => document.getElementById('cat-scroll').scrollBy({ left: -300, behavior: 'smooth' })}
              className="hover-scale"
              style={{
                width: '50px', height: '50px', backgroundColor: '#1e3a29', color: 'white', border: 'none',
                cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
                borderTopLeftRadius: '5px', borderTopRightRadius: '5px'
              }}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M19 12H5M12 19l-7-7 7-7" /></svg>
            </button>
            <button
              onClick={() => document.getElementById('cat-scroll').scrollBy({ left: 300, behavior: 'smooth' })}
              className="hover-scale"
              style={{
                width: '50px', height: '50px', backgroundColor: '#1e3a29', color: 'white', border: 'none',
                cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center',
                borderBottomLeftRadius: '5px', borderBottomRightRadius: '5px'
              }}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M5 12h14M12 5l7 7-7 7" /></svg>
            </button>
          </div>
        </div>

        <div id="cat-scroll" style={{
          display: 'flex',
          gap: '20px',
          overflowX: 'auto',
          padding: '20px 2rem',
          scrollSnapType: 'x mandatory',
          scrollbarWidth: 'none', /* Firefox */
          msOverflowStyle: 'none'  /* IE 10+ */
        }}>
          {/* Hide scrollbar for Chrome/Safari */
            /* <style>{`#cat-scroll::-webkit-scrollbar { display: none; }`}</style> */
          }

          {categories.map((cat) => {
            const name = cat.category_name;
            const id = cat.category_id;
            // Map known category names to local/Unsplash images
            const imageMap = {
              'Personal Care': catPersonalCare,
              'Home & Kitchen': catHomeKitchen,
              'Cleaning': catCleaning,
              'Hair Care': catHairCare,
              'Clean Beauty': catCleanBeauty,
              'Kids': catKids,
              'Zero Waste': 'https://images.unsplash.com/photo-1530587191325-3db32d826c18?auto=format&fit=crop&w=600&q=80',
              'Biodegradable': 'https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=600&q=80',
            };
            // Use backend image_url if available, else mapped image, else generic fallback
            const img = cat.image_url
              ? `http://localhost:5000/static/uploads/categories/${cat.image_url}`
              : (imageMap[name] || 'https://images.unsplash.com/photo-1472214103451-9374bd1c798e?auto=format&fit=crop&w=600&q=80');

            return (
              <Link key={id} to={`/products?category=${id}`} style={{
                flex: '0 0 280px',
                height: '350px',
                position: 'relative',
                borderRadius: 'var(--radius-md)',
                overflow: 'hidden',
                scrollSnapAlign: 'start',
                boxShadow: '0 4px 15px rgba(0,0,0,0.1)'
              }}>
                <div style={{
                  position: 'absolute', inset: 0,
                  backgroundImage: `url("${img}")`,
                  backgroundSize: 'cover', backgroundPosition: 'center',
                  transition: 'transform 0.5s'
                }} className="cat-img-hover"></div>
                <div style={{
                  position: 'absolute', inset: 0,
                  backgroundColor: 'rgba(0,0,0,0.25)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center'
                }}>
                  <h3 style={{
                    color: 'white',
                    fontSize: '1.8rem',
                    fontWeight: '600',
                    textAlign: 'center',
                    padding: '0 1rem',
                    textShadow: '0 2px 4px rgba(0,0,0,0.3)'
                  }}>{name}</h3>
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Newsletter / CTA */}
      <section style={{ backgroundColor: 'var(--color-primary)', color: 'white', padding: '5rem 0', textAlign: 'center' }}>
        <div className="container">
          <h2 style={{ fontSize: '2rem', marginBottom: '1rem' }}>Join the Eco Movement</h2>
          <p style={{ marginBottom: '2rem', opacity: '0.9' }}>Get simple tips for sustainable living and exclusive offers.</p>
          <form style={{ display: 'inline-flex', gap: '1rem', maxWidth: '500px', width: '100%' }} onSubmit={(e) => { e.preventDefault(); if (email) navigate('/eco-tips'); }}>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required placeholder="Enter your email" style={{ flex: 1, padding: '1rem', borderRadius: '50px', border: 'none', outline: 'none', color: '#333' }} />
            <button className="btn hover-scale" type="submit" style={{ backgroundColor: 'var(--color-secondary)', color: 'var(--color-text-main)', border: 'none', cursor: 'pointer', padding: '1rem 2rem', borderRadius: '50px', fontWeight: 'bold' }}>Subscribe</button>
          </form>
        </div>
      </section>
    </div>
  );
}
