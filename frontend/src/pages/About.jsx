import missionMaterials from '../assets/mission-materials.jpg';
import missionPackaging from '../assets/mission-packaging-final.jpg';
import missionResponsibility from '../assets/mission-responsibility.png';

export default function About() {
    return (
        <div className="fade-in">
            {/* Hero Section */}
            <section style={{
                backgroundColor: '#f9f5f0', // Light earthy background
                padding: '5rem 2rem',
                textAlign: 'center',
                marginBottom: '4rem'
            }}>
                <div className="container">
                    <span style={{
                        color: '#e76f51',
                        textTransform: 'uppercase',
                        letterSpacing: '2px',
                        fontWeight: 'bold',
                        fontSize: '0.9rem',
                        display: 'block',
                        marginBottom: '1rem'
                    }}>
                        How We Find Products
                    </span>
                    <h1 style={{
                        fontSize: '3rem',
                        color: '#264653',
                        fontWeight: '800',
                        marginBottom: '2rem'
                    }}>
                        Our 3 Pillars of Sourcing
                    </h1>
                    <p style={{
                        maxWidth: '700px',
                        margin: '0 auto',
                        fontSize: '1.2rem',
                        color: '#555',
                        lineHeight: '1.6'
                    }}>
                        We curate every item with strict standards. Sourcing isn't just about finding cool products—it's about finding the <i>right</i> products for people and the planet.
                    </p>
                </div>
            </section>

            {/* Pillars Section */}
            <section className="container" style={{ paddingBottom: '6rem' }}>

                {/* Pillar 1 */}
                <div style={{
                    display: 'flex',
                    flexDirection: 'row',
                    alignItems: 'center',
                    gap: '4rem',
                    marginBottom: '5rem',
                    flexWrap: 'wrap'
                }}>
                    <div style={{ flex: 1 }}>
                        <img
                            src={missionMaterials}
                            alt="Materials"
                            style={{ width: '100%', height: '400px', objectFit: 'cover', borderRadius: '1rem', boxShadow: '0 10px 30px rgba(0,0,0,0.1)' }}
                        />
                    </div>
                    <div style={{ flex: 1 }}>
                        <h2 style={{ fontSize: '2rem', color: '#264653', marginBottom: '1rem' }}>1. Materials and Ingredients</h2>
                        <p style={{ fontSize: '1.05rem', color: '#666', lineHeight: '1.7', marginBottom: '1.5rem' }}>
                            We search for the most sustainable and "best-in-class" ingredients and materials in the category.
                            While we prioritize organically-grown materials and ingredients, we occasionally source clothing
                            and other items made of 70% or greater recycled synthetic materials.
                        </p>
                    </div>
                </div>

                {/* Pillar 2 */}
                <div style={{
                    display: 'flex',
                    flexDirection: 'row-reverse',
                    alignItems: 'center',
                    gap: '4rem',
                    marginBottom: '5rem',
                    flexWrap: 'wrap'
                }}>
                    <div style={{ flex: 1 }}>
                        <img
                            src={missionResponsibility}
                            alt="Company Responsibility"
                            style={{ width: '100%', height: '400px', objectFit: 'cover', objectPosition: 'bottom', borderRadius: '1rem', boxShadow: '0 10px 30px rgba(0,0,0,0.1)' }}
                        />
                    </div>
                    <div style={{ flex: 1 }}>
                        <h2 style={{ fontSize: '2rem', color: '#264653', marginBottom: '1rem' }}>2. Company Responsibility</h2>
                        <p style={{ fontSize: '1.05rem', color: '#666', lineHeight: '1.7', marginBottom: '1.5rem' }}>
                            We seek out those who go the extra mile to ensure that that their goods are made ethically and with respect
                            to their workers and communities. While we get excited to see certifications like Fair Trade and B Corp,
                            we also support smaller brands that are equally committed to ethical practices.
                        </p>
                    </div>
                </div>

                {/* Pillar 3 */}
                <div style={{
                    display: 'flex',
                    flexDirection: 'row',
                    alignItems: 'center',
                    gap: '4rem',
                    marginBottom: '5rem',
                    flexWrap: 'wrap'
                }}>
                    <div style={{ flex: 1 }}>
                        <img
                            src={missionPackaging}
                            alt="Packaging"
                            style={{ width: '100%', height: '400px', objectFit: 'cover', borderRadius: '1rem', boxShadow: '0 10px 30px rgba(0,0,0,0.1)' }}
                        />
                    </div>
                    <div style={{ flex: 1 }}>
                        <h2 style={{ fontSize: '2rem', color: '#264653', marginBottom: '1rem' }}>3. Sustainable Packaging</h2>
                        <p style={{ fontSize: '1.05rem', color: '#666', lineHeight: '1.7', marginBottom: '1.5rem' }}>
                            We require that all our brands think about the end-of-life of their packaging. We prioritize
                            plastic-free, compostable, and recyclable packaging materials to ensure nothing leaves a lasting
                            trace on our planet.
                        </p>
                    </div>
                </div>

            </section>
        </div>
    );
}
