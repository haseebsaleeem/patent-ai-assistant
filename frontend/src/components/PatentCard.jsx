import SimilarityGauge from "./SimilarityGauge";

export default function PatentCard({ match, index }) {
    const number = String(index + 1).padStart(2, "0");

    return (
        <div className="card p-6">
            <div className="mb-3 flex items-start justify-between gap-4">
                <span className="font-mono text-xs text-ink-faint">#{number}</span>
                <span className="font-mono text-xs text-ink-faint">
                    {match.patent_number || match.publication_number}
                </span>
            </div>

            <h3 className="mb-2 text-lg font-semibold leading-snug text-ink">{match.title}</h3>

            <div className="mb-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink-muted">
                {match.publication_date && <span>Published {match.publication_date}</span>}
                {match.filing_date && <span>Filed {match.filing_date}</span>}
                {match.inventors && <span>Inventor(s): {match.inventors}</span>}
            </div>

            {match.cpc_label && (
                <div className="mb-3">
                    <span className="chip">{match.cpc_label}</span>
                </div>
            )}

            <p className="mb-4 text-sm leading-relaxed text-ink-muted">{match.abstract}</p>

            <div className="mb-5">
                <SimilarityGauge score={match.similarity_score} />
            </div>

            <div className="mb-5 space-y-4">
                <div>
                    <div className="mb-1 text-xs font-semibold text-ink-muted">Why it matched</div>
                    <p className="text-sm text-ink">{match.why_relevant}</p>
                </div>
                {match.matching_concepts?.length > 0 && (
                    <div className="flex flex-wrap gap-2">
                        {match.matching_concepts.map((concept, i) => (
                            <span key={i} className="chip">{concept}</span>
                        ))}
                    </div>
                )}
                <div>
                    <div className="mb-1 text-xs font-semibold text-ink-muted">How it differs</div>
                    <p className="text-sm text-ink">{match.key_differences}</p>
                </div>
            </div>

            {match.source_url && (
                <a
                    href={match.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-medium text-accent transition-colors hover:text-accent-hover"
                >
                    View full patent on Google Patents ↗
                </a>
            )}
        </div>
    );
}