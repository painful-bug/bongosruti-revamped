import React from 'react';

/**
 * Overlay to force user interaction for audio autoplay policy.
 * 
 * @param {Object} props
 * @param {Function} props.onStart - Callback when user interacts
 */
const StartOverlay = ({ onStart }) => {
    return (
        <div
            role="dialog"
            aria-modal="true"
            aria-label="Welcome to BongoSruti"
            style={{
                position: 'fixed',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                backgroundColor: 'rgba(0, 0, 0, 0.85)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 9999,
                cursor: 'pointer'
            }}
            onClick={onStart}
            onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    onStart();
                }
            }}
            tabIndex="0"
            ref={(el) => el && el.focus()}
        >
            <div style={{
                backgroundColor: 'var(--color-surface)',
                padding: 'var(--space-6)',
                borderRadius: 'var(--radius-lg)',
                boxShadow: 'var(--shadow-lg)',
                maxWidth: '500px',
                width: '90%',
                textAlign: 'center',
                border: '2px solid var(--color-primary)'
            }}>
                <h2 style={{
                    fontSize: '2rem',
                    marginBottom: 'var(--space-4)',
                    color: 'var(--color-primary)'
                }}>
                    Welcome to BongoSruti
                </h2>
                <p style={{
                    fontSize: '1.2rem',
                    marginBottom: 'var(--space-6)',
                    lineHeight: '1.6'
                }}>
                    Click anywhere or press Enter to start using the application.
                </p>
                <button
                    className="btn btn--primary btn--large"
                    onClick={(e) => {
                        e.stopPropagation();
                        onStart();
                    }}
                    aria-label="Start Application"
                >
                    Start Application
                </button>
            </div>
        </div>
    );
};

export default StartOverlay;
