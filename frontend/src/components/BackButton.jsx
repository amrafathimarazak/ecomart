import { useNavigate, useLocation } from 'react-router-dom';

export default function BackButton() {
    const navigate = useNavigate();
    const location = useLocation();

    // Don't show the back button on the home page
    if (location.pathname === '/') {
        return null;
    }

    return (
        <button
            onClick={() => navigate(-1)}
            style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.5rem',
                background: 'none',
                border: 'none',
                color: 'var(--color-primary)',
                fontWeight: '600',
                fontSize: '0.95rem',
                cursor: 'pointer',
                padding: '0.5rem 1rem',
                margin: '1rem 0 0 1rem',
                transition: 'opacity 0.2s',
            }}
            onMouseOver={(e) => e.currentTarget.style.opacity = '0.8'}
            onMouseOut={(e) => e.currentTarget.style.opacity = '1'}
        >
            <svg
                xmlns="http://www.w3.org/2000/svg"
                width="18"
                height="18"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
            >
                <line x1="19" y1="12" x2="5" y2="12"></line>
                <polyline points="12 19 5 12 12 5"></polyline>
            </svg>
            Back
        </button>
    );
}
