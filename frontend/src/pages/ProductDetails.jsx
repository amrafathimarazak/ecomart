import { useParams, Link } from 'react-router-dom';
import { useState, useEffect } from 'react';
import api from '../services/api';
import { useCart } from '../context/CartContext';

export default function ProductDetails() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [activeTab, setActiveTab] = useState('description');
  const [selectedOption, setSelectedOption] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [reviewStats, setReviewStats] = useState({ average: 0, total: 0 });
  const [newReview, setNewReview] = useState({ rating: 5, comment: '' });
  const [reviewError, setReviewError] = useState('');
  const [reviewSuccess, setReviewSuccess] = useState('');
  const { addToCart } = useCart();

  const [user, setUser] = useState(null);
  const [inWishlist, setInWishlist] = useState(false);

  useEffect(() => {
    const fetchProductAndWishlist = async () => {
      try {
        const response = await api.get(`/api/products/${id}`);
        setProduct(response.data);

        if (response.data.buying_options) {
          try {
            const options = typeof response.data.buying_options === 'string'
              ? JSON.parse(response.data.buying_options)
              : response.data.buying_options;

            if (options && options.length > 0) {
              setSelectedOption(options[0]);
            }
          } catch (e) {
            console.error("Error parsing buying options", e);
          }
        }

        // Check if user is logged in and product is in wishlist
        const storedUser = localStorage.getItem('user');
        if (storedUser) {
          const parsedUser = JSON.parse(storedUser);
          setUser(parsedUser);
          if (parsedUser.type === 'customer' && parsedUser.details) {
            const wlResponse = await api.get(`/api/wishlist?customer_id=${parsedUser.details.customer_id}`);
            const isWished = wlResponse.data.some(item => String(item.item_id) === String(id));
            setInWishlist(isWished);
          }
        }

        // Fetch Reviews
        const reviewResponse = await api.get(`/api/reviews/${id}`);
        setReviews(reviewResponse.data.reviews || []);
        setReviewStats({
          average: reviewResponse.data.average_rating || 0,
          total: reviewResponse.data.total_reviews || 0
        });

      } catch (err) {
        console.error('Error details:', err);
        setError('Failed to load product details.');
      } finally {
        setLoading(false);
      }
    };
    fetchProductAndWishlist();
  }, [id]);

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    if (!user || user.type !== 'customer') {
      setReviewError('You must be logged in as a customer to submit a review.');
      return;
    }
    setReviewError('');
    setReviewSuccess('');

    try {
      await api.post('/api/reviews', {
        item_id: id,
        customer_id: user.details.customer_id,
        rating: newReview.rating,
        comment: newReview.comment
      });
      setReviewSuccess('Review submitted successfully!');
      setNewReview({ rating: 5, comment: '' });

      // Refresh reviews
      const reviewResponse = await api.get(`/api/reviews/${id}`);
      setReviews(reviewResponse.data.reviews || []);
      setReviewStats({
        average: reviewResponse.data.average_rating || 0,
        total: reviewResponse.data.total_reviews || 0
      });
    } catch (err) {
      setReviewError(err.response?.data?.error || 'Failed to submit review.');
    }
  };

  const handleWishlistToggle = async () => {
    if (!user || user.type !== 'customer') {
      alert('Please login as a customer to add items to wishlist.');
      return;
    }
    try {
      const response = await api.post('/api/wishlist/toggle', {
        customer_id: user.details.customer_id,
        item_id: id
      });
      if (response.data.status === 'added') setInWishlist(true);
      else if (response.data.status === 'removed') setInWishlist(false);
    } catch (error) {
      console.error('Error toggling wishlist:', error);
    }
  };

  const handleAddToCart = () => {
    const itemToAdd = {
      ...product,
      selectedOption: selectedOption
    };
    addToCart(itemToAdd, quantity); // Note: addToCart might need update to handle options
    alert(`Added ${quantity} ${product.item_name}(s) to your cart!`);
  };

  // Image State
  const [activeImage, setActiveImage] = useState(null);

  useEffect(() => {
    if (product) {
      // Determine initial image (Main or Fallback)
      const main = getMainImage();
      setActiveImage(main);
    }
  }, [product]);

  // Helper to construct URL
  const getImageUrl = (filename) => {
    if (!filename) return null;
    if (filename.startsWith('http') || filename.startsWith('data:')) return filename;
    return `http://localhost:5000/static/uploads/products/${filename}`;
  };

  // Logic to get main image for initialization
  const getMainImage = () => {
    if (product?.item_image && product.item_image.length > 2) {
      return getImageUrl(product.item_image);
    }
    // Fallback logic from before
    const name = product?.item_name ? product.item_name.toLowerCase() : '';
    if (name.includes('haakaa') || (name.includes('baby') && name.includes('brush'))) {
      return "https://images.unsplash.com/photo-1519689680058-324335c77eba?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    }
    if (name.includes('shampoo') || name.includes('soap') || name.includes('block')) {
      return "https://images.unsplash.com/photo-1600857062241-98e5dba9f214?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    }
    if (name.includes('brush') || name.includes('bamboo')) {
      return "https://images.unsplash.com/photo-1603960358482-12a146430932?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    }
    if (name.includes('sponge') || name.includes('cloth') || name.includes('scrubber')) {
      return "https://images.unsplash.com/photo-1596450529514-6b956324d673?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    }
    if (name.includes('gloves')) {
      return "https://images.unsplash.com/photo-1594498653385-d5172c532c00?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
    }
    return "https://images.unsplash.com/photo-1542601906990-24d4c16c3f6d?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80";
  };

  if (loading) return <div className="container" style={{ padding: '4rem' }}>Loading...</div>;
  if (error) return <div className="container" style={{ padding: '4rem', color: 'red' }}>{error}</div>;
  if (!product) return <div className="container" style={{ padding: '4rem' }}>Product not found.</div>;



  let buyingOptions = [];
  if (product.buying_options) {
    if (typeof product.buying_options === 'string') {
      try {
        buyingOptions = JSON.parse(product.buying_options);
      } catch (e) {
        console.error("Failed to parse buying options:", e);
      }
    } else {
      buyingOptions = product.buying_options;
    }
  }

  const currentPrice = selectedOption ? selectedOption.price : product.item_price;

  // Collect all images (Main + Additional)
  const allImages = [];
  if (product.item_image && typeof product.item_image === 'string' && product.item_image.length > 2) {
    allImages.push(getImageUrl(product.item_image));
  }
  if (product.images && Array.isArray(product.images)) {
    product.images.forEach(img => {
      const url = getImageUrl(img);
      if (url && !allImages.includes(url)) {
        allImages.push(url);
      }
    });
  }
  // If no uploaded images, use the single fallback as the only "image"
  if (allImages.length === 0) {
    allImages.push(getMainImage());
  }

  return (
    <div className="container fade-in" style={{ padding: '6rem 2rem', minHeight: '80vh' }}>
      <Link to="/products" style={{
        color: 'var(--color-text-muted)',
        textDecoration: 'none',
        marginBottom: '2rem',
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.5rem',
        fontSize: '0.9rem',
        fontWeight: '500'
      }}>
        &larr; Back to Shop
      </Link>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))', gap: '4rem', alignItems: 'start' }}>
        {/* Left: Image Section */}
        <div>
          <div style={{ position: 'relative', borderRadius: 'var(--radius-lg)', overflow: 'hidden', boxShadow: 'var(--shadow-md)', marginBottom: '1rem' }}>
            <img
              src={activeImage || getMainImage()}
              alt={product.item_name}
              style={{ width: '100%', height: 'auto', display: 'block', aspectRatio: '1/1', objectFit: 'cover' }}
            />
          </div>
          {/* Thumbnails */}
          {allImages.length > 1 && (
            <div style={{ display: 'flex', gap: '10px', overflowX: 'auto', paddingBottom: '5px' }}>
              {allImages.map((img, idx) => (
                <div
                  key={idx}
                  onClick={() => setActiveImage(img)}
                  style={{
                    width: '80px',
                    height: '80px',
                    borderRadius: 'var(--radius-md)',
                    overflow: 'hidden',
                    cursor: 'pointer',
                    border: activeImage === img ? '2px solid var(--color-primary)' : '2px solid transparent',
                    opacity: activeImage === img ? 1 : 0.7,
                    transition: 'all 0.2s'
                  }}
                >
                  <img src={img} alt={`View ${idx}`} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Right: Info */}
        <div>
          <span style={{
            display: 'inline-block',
            padding: '0.25rem 0.75rem',
            backgroundColor: 'var(--color-accent)',
            color: 'var(--color-primary)',
            borderRadius: '50px',
            fontSize: '0.8rem',
            fontWeight: '600',
            marginBottom: '1rem',
            textTransform: 'uppercase',
            letterSpacing: '1px'
          }}>
            {product.ecocertification || 'Eco-Friendly'}
          </span>
          <h1 style={{ fontSize: '3rem', color: 'var(--color-text-main)', marginBottom: '0.5rem', lineHeight: '1.1' }}>{product.item_name}</h1>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem', color: '#f59e0b' }}>
            <span style={{ fontSize: '1.2rem' }}>★ {reviewStats.average.toFixed(1)}</span>
            <span style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem' }}>({reviewStats.total} Reviews)</span>
          </div>

          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--color-primary)', marginBottom: '0.5rem' }}>
            ₹{currentPrice}
          </div>
          {product.item_stock !== undefined && (
            <div style={{ marginBottom: '1.5rem', fontSize: '0.95rem', fontWeight: '600', color: product.item_stock > 0 ? '#16a34a' : '#ef4444' }}>
              {product.item_stock > 0 ? `In Stock: ${product.item_stock}` : 'Out of Stock'}
            </div>
          )}

          <div style={{
            height: '1px',
            backgroundColor: 'rgba(0,0,0,0.05)',
            margin: '0 0 2rem 0'
          }}></div>

          {/* Buying Options */}
          {buyingOptions && buyingOptions.length > 0 && (
            <div style={{ marginBottom: '2rem' }}>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600', color: 'var(--color-text-main)' }}>Buying Options:</label>
              <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                {buyingOptions.map((opt, idx) => (
                  <button
                    key={idx}
                    onClick={() => setSelectedOption(opt)}
                    style={{
                      padding: '0.5rem 1rem',
                      border: selectedOption?.name === opt.name ? '2px solid var(--color-primary)' : '1px solid #ddd',
                      backgroundColor: selectedOption?.name === opt.name ? 'var(--color-accent)' : 'transparent',
                      color: selectedOption?.name === opt.name ? 'var(--color-primary)' : 'var(--color-text-muted)',
                      borderRadius: 'var(--radius-md)',
                      cursor: 'pointer',
                      fontSize: '0.9rem',
                      fontWeight: selectedOption?.name === opt.name ? '600' : '400',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    {opt.name} - ₹{opt.price}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div style={{ display: 'flex', alignItems: 'center', gap: '1.5rem', marginBottom: '3rem' }}>
            <div style={{
              display: 'flex',
              alignItems: 'center',
              border: '1px solid #ddd',
              borderRadius: '50px',
              padding: '0.25rem'
            }}>
              <button
                onClick={() => setQuantity(Math.max(1, quantity - 1))}
                style={{ width: '40px', height: '40px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'pointer', fontSize: '1.2rem', color: 'var(--color-text-muted)' }}
                className="hover-bg"
              >-</button>
              <span style={{ width: '40px', textAlign: 'center', fontWeight: '600' }}>{quantity}</span>
              <button
                onClick={() => product.item_stock !== undefined ? setQuantity(Math.min(product.item_stock, quantity + 1)) : setQuantity(quantity + 1)}
                style={{ width: '40px', height: '40px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: product.item_stock !== undefined && quantity >= product.item_stock ? 'not-allowed' : 'pointer', fontSize: '1.2rem', color: product.item_stock !== undefined && quantity >= product.item_stock ? '#ccc' : 'var(--color-text-muted)' }}
                className="hover-bg"
                disabled={product.item_stock !== undefined && quantity >= product.item_stock}
              >+</button>
            </div>

            <button
              onClick={handleAddToCart}
              className="btn btn-primary"
              disabled={product.item_stock === 0}
              style={{ flex: 1, padding: '1rem 2rem', fontSize: '1rem', opacity: product.item_stock === 0 ? 0.6 : 1, cursor: product.item_stock === 0 ? 'not-allowed' : 'pointer' }}
            >
              {product.item_stock === 0 ? 'Out of Stock' : `Add to Cart - ₹${(currentPrice * quantity).toFixed(2)}`}
            </button>

            <button
              onClick={handleWishlistToggle}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: '1rem',
                borderRadius: '50%',
                border: '1px solid #ddd',
                backgroundColor: 'white',
                cursor: 'pointer',
                color: inWishlist ? '#ff4d4f' : '#666',
                boxShadow: 'var(--shadow-sm)',
                transition: 'all 0.2s ease'
              }}
              onMouseOver={(e) => { e.currentTarget.style.transform = 'scale(1.05)'; e.currentTarget.style.boxShadow = 'var(--shadow-md)'; }}
              onMouseOut={(e) => { e.currentTarget.style.transform = 'scale(1)'; e.currentTarget.style.boxShadow = 'var(--shadow-sm)'; }}
              title={inWishlist ? "Remove from wishlist" : "Add to wishlist"}
            >
              <svg width="24" height="24" viewBox="0 0 24 24" fill={inWishlist ? "currentColor" : "none"} stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
              </svg>
            </button>
          </div>
          {/* Sustainability Features Icons */}
          <div style={{ display: 'flex', gap: '2rem', marginBottom: '3rem', flexWrap: 'wrap' }}>
            {product.packaging && typeof product.packaging === 'string' && product.packaging.toLowerCase().includes('plastic') && (
              <div style={{ textAlign: 'center' }}><span style={{ fontSize: '1.5rem' }}>🚫</span><br /><small>Plastic Free</small></div>
            )}
            {((product.ecocertification && product.ecocertification.toLowerCase().includes('biodegradable')) || (product.sustainability_description && product.sustainability_description.toLowerCase().includes('biodegradable'))) && (
              <div style={{ textAlign: 'center' }}><span style={{ fontSize: '1.5rem' }}>🌱</span><br /><small>Biodegradable</small></div>
            )}
            {((product.ecocertification && typeof product.ecocertification === 'string' && product.ecocertification.toLowerCase().includes('cruelty')) || (product.sustainability_description && typeof product.sustainability_description === 'string' && product.sustainability_description.toLowerCase().includes('cruelty'))) && (
              <div style={{ textAlign: 'center' }}><span style={{ fontSize: '1.5rem' }}>🐰</span><br /><small>Cruelty Free</small></div>
            )}
          </div>
        </div>
      </div>

      {/* Tabs Section */}
      <div style={{ marginTop: '6rem' }}>
        <div style={{ display: 'flex', borderBottom: '1px solid #eee', marginBottom: '2rem', gap: '2rem' }}>
          <button
            onClick={() => setActiveTab('description')}
            style={{
              padding: '1rem 2rem',
              backgroundColor: 'transparent',
              border: 'none',
              borderBottom: activeTab === 'description' ? '2px solid var(--color-primary)' : '2px solid transparent',
              color: activeTab === 'description' ? 'var(--color-primary)' : 'var(--color-text-muted)',
              fontWeight: '600',
              fontSize: '1rem',
              cursor: 'pointer',
              textTransform: 'capitalize'
            }}
          >
            Description
          </button>
          <button
            onClick={() => setActiveTab('reviews')}
            style={{
              padding: '1rem 2rem',
              backgroundColor: 'transparent',
              border: 'none',
              borderBottom: activeTab === 'reviews' ? '2px solid var(--color-primary)' : '2px solid transparent',
              color: activeTab === 'reviews' ? 'var(--color-primary)' : 'var(--color-text-muted)',
              fontWeight: '600',
              fontSize: '1rem',
              cursor: 'pointer',
              textTransform: 'capitalize'
            }}
          >
            Reviews ({reviewStats.total})
          </button>
        </div>

        <div className="fade-in" style={{ maxWidth: '800px', lineHeight: '1.8', color: 'var(--color-text-muted)' }}>
          {activeTab === 'description' && (
            <div>
              <h3>Description</h3>
              <p>{product.item_description || product.description}</p>
            </div>
          )}

          {activeTab === 'reviews' && (
            <div>
              <h3>Customer Reviews</h3>
              {user && user.type === 'customer' && (
                <div style={{ background: '#f9f9f9', padding: '2rem', borderRadius: 'var(--radius-md)', marginBottom: '2rem' }}>
                  <h4>Write a Review</h4>
                  {reviewError && <div style={{ color: 'red', marginBottom: '1rem' }}>{reviewError}</div>}
                  {reviewSuccess && <div style={{ color: 'green', marginBottom: '1rem' }}>{reviewSuccess}</div>}
                  <form onSubmit={handleReviewSubmit}>
                    <div style={{ marginBottom: '1rem' }}>
                      <label style={{ display: 'block', marginBottom: '0.5rem' }}>Rating</label>
                      <select
                        value={newReview.rating}
                        onChange={(e) => setNewReview({ ...newReview, rating: parseInt(e.target.value) })}
                        style={{ padding: '0.5rem', borderRadius: '4px', border: '1px solid #ccc', width: '100px' }}
                      >
                        <option value={5}>5 ★ - Excellent</option>
                        <option value={4}>4 ★ - Good</option>
                        <option value={3}>3 ★ - Okay</option>
                        <option value={2}>2 ★ - Fair</option>
                        <option value={1}>1 ★ - Poor</option>
                      </select>
                    </div>
                    <div style={{ marginBottom: '1rem' }}>
                      <label style={{ display: 'block', marginBottom: '0.5rem' }}>Comment</label>
                      <textarea
                        value={newReview.comment}
                        onChange={(e) => setNewReview({ ...newReview, comment: e.target.value })}
                        rows="3"
                        style={{ width: '100%', padding: '0.5rem', borderRadius: '4px', border: '1px solid #ccc' }}
                        required
                      ></textarea>
                    </div>
                    <button type="submit" className="btn btn-primary" style={{ padding: '0.5rem 1.5rem' }}>Submit Review</button>
                  </form>
                </div>
              )}

              {reviews.length === 0 ? (
                <p>No reviews yet. Be the first to review!</p>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                  {reviews.map((rev) => (
                    <div key={rev.review_id} style={{ borderBottom: '1px solid #eee', paddingBottom: '1.5rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                        <strong>{rev.cust_fname} {rev.cust_lname}</strong>
                        <span style={{ color: '#f59e0b', fontSize: '1.1rem' }}>
                          {'★'.repeat(rev.rating)}{'☆'.repeat(5 - rev.rating)}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.8rem', color: '#999', marginBottom: '0.5rem' }}>{rev.created_at}</div>
                      <p style={{ margin: 0, color: 'var(--color-text-main)' }}>{rev.comment}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
