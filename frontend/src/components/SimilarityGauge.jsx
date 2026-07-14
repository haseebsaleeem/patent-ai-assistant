export default function SimilarityGauge({ score }) {
    const pct = Math.max(0, Math.min(100, Math.round(score * 100)));

    return (
        <div className="w-full">
            <div className="mb-1.5 flex items-center justify-between">
                <span className="text-xs font-medium text-ink-muted">Similarity match</span>
                <span className="font-mono text-sm font-semibold text-accent">{pct}%</span>
            </div>
            <div className="h-1.5 w-full overflow-hidden rounded-pill bg-surface-raised">
                <div
                    className="h-full rounded-pill bg-gradient-to-r from-accent/70 to-accent"
                    style={{ width: `${pct}%` }}
                />
            </div>
        </div>
    );
}