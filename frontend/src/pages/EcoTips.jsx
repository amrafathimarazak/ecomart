import { useEffect } from 'react';
import { Link } from 'react-router-dom';
import confetti from 'canvas-confetti';

export default function EcoTips() {
    useEffect(() => {
        // Celebrate joining the movement!
        setTimeout(() => {
            confetti({
                particleCount: 150,
                spread: 70,
                origin: { y: 0.4 },
                colors: ['#16a34a', '#dcfce7', '#4ade80']
            });
        }, 300);
    }, []);

    const tips = [
        {
            title: 'Ditch Single-Use Plastics',
            desc: 'Swap plastic water bottles, bags, and straws for reusable alternatives like stainless steel bottles, cloth totes, and bamboo straws. It dramatically reduces ocean waste.',
            icon: '🌊',
            color: '#cffafe' // blue-100
        },
        {
            title: 'Compost Your Scraps',
            desc: 'Turn your fruit peels, coffee grounds, and vegetable scraps into nutrient-rich soil. Composting reduces methane emissions from landfills.',
            icon: '🌱',
            color: '#dcfce7' // green-100
        },
        {
            title: 'Embrace Second-Hand',
            desc: 'Before buying new, check thrift stores, consignment shops, or online marketplaces. Extending the life of clothing and furniture saves massive amounts of water and energy.',
            icon: '👕',
            color: '#fae8ff' // fuchsia-100
        },
        {
            title: 'Conserve Energy at Home',
            desc: 'Switch to LED bulbs, unplug electronics when not in use, and use a programmable thermostat. Small changes significantly lower your carbon footprint.',
            icon: '💡',
            color: '#fef08a' // yellow-200
        },
        {
            title: 'Eat More Plant-Based Meals',
            desc: 'Incorporating more vegetables and fewer animal products into your diet even a few days a week can vastly reduce greenhouse gas emissions and water usage.',
            icon: '🥦',
            color: '#d9f99d' // lime-200
        },
        {
            title: 'Choose Sustainable Brands',
            desc: 'Support companies that prioritize ethical sourcing, minimal packaging, and fair trade practices. Vote with your wallet!',
            icon: '🌍',
            color: '#e0e7ff' // indigo-100
        }
    ];

    return (
        <div className="fade-in" style={{ minHeight: '80vh', backgroundColor: '#f9fbf9' }}>
            {/* Header Section */}
            <section style={{ backgroundColor: 'var(--color-primary)', color: 'white', padding: '4rem 2rem', textAlign: 'center' }}>
                <div className="container">
                    <div style={{ display: 'inline-block', padding: '1rem', backgroundColor: 'rgba(255,255,255,0.1)', borderRadius: '50%', marginBottom: '1rem' }}>
                        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
                        </svg>
                    </div>
                    <h1 style={{ fontSize: '3rem', marginBottom: '1rem', fontFamily: 'var(--font-heading)' }}>
                        Welcome to the Movement!
                    </h1>
                    <p style={{ fontSize: '1.2rem', maxWidth: '600px', margin: '0 auto', opacity: 0.9 }}>
                        Thank you for subscribing. You've just taken a great step towards a more sustainable lifestyle.
                        Here are some actionable tips to get you started on your eco-journey.
                    </p>
                </div>
            </section>

            {/* Tips Grid */}
            <section className="container" style={{ padding: '4rem 2rem' }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2rem' }}>
                    {tips.map((tip, index) => (
                        <div key={index} style={{
                            backgroundColor: 'white',
                            padding: '2rem',
                            borderRadius: '12px',
                            boxShadow: '0 4px 15px rgba(0,0,0,0.05)',
                            transition: 'transform 0.3s ease, box-shadow 0.3s ease',
                            borderTop: `5px solid ${tip.color}`
                        }}
                            className="hover-card"
                            onMouseOver={(e) => { e.currentTarget.style.transform = 'translateY(-5px)'; e.currentTarget.style.boxShadow = '0 10px 25px rgba(0,0,0,0.1)'; }}
                            onMouseOut={(e) => { e.currentTarget.style.transform = 'translateY(0)'; e.currentTarget.style.boxShadow = '0 4px 15px rgba(0,0,0,0.05)'; }}
                        >
                            <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>
                                {tip.icon}
                            </div>
                            <h3 style={{ fontSize: '1.4rem', color: 'var(--color-primary)', marginBottom: '1rem' }}>
                                {tip.title}
                            </h3>
                            <p style={{ color: 'var(--color-text-muted)', lineHeight: '1.6' }}>
                                {tip.desc}
                            </p>
                        </div>
                    ))}
                </div>

                <div style={{ textAlign: 'center', marginTop: '4rem' }}>
                    <h3 style={{ fontSize: '1.5rem', marginBottom: '1.5rem', color: 'var(--color-text-main)' }}>
                        Ready to make a difference?
                    </h3>
                    <Link to="/products" className="btn btn-primary" style={{ padding: '1rem 2.5rem', fontSize: '1.1rem' }}>
                        Shop Eco-Friendly Products
                    </Link>
                </div>
            </section>
        </div>
    );
}
