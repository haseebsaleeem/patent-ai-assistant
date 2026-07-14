export default function BlueprintIllustration() {
    return (
        <svg viewBox="0 0 400 260" className="w-full h-auto text-blueprint-light" fill="none" stroke="currentColor" strokeWidth="1">
            <rect x="20" y="20" width="360" height="220" stroke="currentColor" strokeOpacity="0.3" />
            <circle cx="140" cy="120" r="46" />
            <rect x="230" y="80" width="90" height="60" />
            <line x1="186" y1="120" x2="230" y2="110" />
            <line x1="140" y1="74" x2="140" y2="40" />
            <line x1="230" y1="110" x2="200" y2="60" />

            <circle cx="140" cy="40" r="9" />
            <text x="140" y="44" textAnchor="middle" fontSize="9" fontFamily="IBM Plex Mono, monospace" fill="currentColor" stroke="none">10</text>

            <circle cx="200" cy="60" r="9" />
            <text x="200" y="64" textAnchor="middle" fontSize="9" fontFamily="IBM Plex Mono, monospace" fill="currentColor" stroke="none">12</text>

            <circle cx="320" cy="180" r="9" />
            <text x="320" y="184" textAnchor="middle" fontSize="9" fontFamily="IBM Plex Mono, monospace" fill="currentColor" stroke="none">14</text>
            <line x1="320" y1="171" x2="300" y2="140" />

            <text x="20" y="255" fontSize="10" fontFamily="IBM Plex Mono, monospace" fill="currentColor" stroke="none" opacity="0.6">FIG. 1</text>
        </svg>
    );
}