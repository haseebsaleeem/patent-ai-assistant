import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHistory, deleteHistoryItem } from "../api/client";
import RiskStamp from "../components/RiskStamp";

export default function HistoryPage() {
    const [items, setItems] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const load = () => {
        setLoading(true);
        getHistory(50).then(setItems).catch(() => setError("Could not load search history.")).finally(() => setLoading(false));
    };

    useEffect(load, []);

    const handleDelete = async (id, e) => {
        e.preventDefault();
        e.stopPropagation();
        await deleteHistoryItem(id);
        setItems((prev) => prev.filter((item) => item.id !== id));
    };

    if (loading) return <div className="mx-auto max-w-3xl px-6 py-16"><p className="text-sm text-ink-muted">Loading history…</p></div>;
    if (error) return <div className="mx-auto max-w-3xl px-6 py-16"><p className="text-danger">{error}</p></div>;

    return (
        <div className="mx-auto max-w-3xl px-6 py-12">
            <h1 className="mb-8 text-2xl font-bold text-ink">Search History</h1>

            {items.length === 0 ? (
                <div className="card p-6">
                    <p className="mb-4 text-sm text-ink-muted">No searches yet.</p>
                    <Link to="/" className="text-sm font-medium text-accent hover:text-accent-hover">Run your first prior art search</Link>
                </div>
            ) : (
                <div className="space-y-3">
                    {items.map((item) => (
                        <Link
                            key={item.id}
                            to={`/results/${item.id}`}
                            className="card flex items-center justify-between gap-4 p-5 transition-colors hover:border-line-light"
                        >
                            <div className="min-w-0">
                                <div className="mb-1 text-xs text-ink-faint">
                                    {new Date(item.created_at).toLocaleString()}
                                </div>
                                <p className="truncate text-sm text-ink">{item.idea_text}</p>
                            </div>
                            <div className="flex shrink-0 items-center gap-4">
                                {item.risk_level && <RiskStamp riskLevel={item.risk_level} />}
                                <button onClick={(e) => handleDelete(item.id, e)} className="text-xs text-ink-faint transition-colors hover:text-danger">
                                    Delete
                                </button>
                            </div>
                        </Link>
                    ))}
                </div>
            )}
        </div>
    );
}