import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { searchPatents } from "../api/client";

const TOP_K_OPTIONS = [5, 10, 15, 20];

export default function SearchPage() {
    const [ideaText, setIdeaText] = useState("");
    const [topK, setTopK] = useState(10);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    const charCount = ideaText.length;
    const isValid = charCount >= 20 && charCount <= 5000;

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!isValid || loading) return;

        setLoading(true);
        setError(null);
        try {
            const result = await searchPatents(ideaText, topK);
            navigate(`/results/${result.search_id}`);
        } catch (err) {
            setError(err?.response?.data?.detail || "Something went wrong while searching. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="relative overflow-hidden">
            <div
                className="pointer-events-none absolute -top-32 left-1/2 h-[400px] w-[600px] -translate-x-1/2 rounded-full opacity-20 blur-3xl"
                style={{ background: "radial-gradient(closest-side, #E0A84C, transparent)" }}
            />

            <div className="relative mx-auto max-w-2xl px-6 pb-16 pt-20">
                <div className="mb-10 text-center">
                    <div className="mb-3 inline-block text-xs font-semibold uppercase tracking-wide text-accent">
                        AI Prior Art Search
                    </div>
                    <h1 className="mb-4 text-4xl font-bold leading-tight text-ink">
                        Describe your invention.<br />We'll find what's already been filed.
                    </h1>
                    <p className="mx-auto max-w-lg leading-relaxed text-ink-muted">
                        Write a plain-language description of your product or idea. The assistant extracts the
                        underlying technical concepts, searches the patent corpus, and returns an AI-generated
                        novelty assessment with the closest matching prior art.
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="card p-6">
                    <label className="mb-2 block text-xs font-semibold text-ink-muted">
                        Invention description
                    </label>
                    <textarea
                        value={ideaText}
                        onChange={(e) => setIdeaText(e.target.value)}
                        rows={7}
                        placeholder="e.g. A smart water bottle that tracks hydration levels and reminds the user to drink water via a mobile app, using a pressure sensor at the base to measure remaining liquid."
                        className="input-field mb-2 resize-none"
                    />
                    <div className="mb-6 flex items-center justify-between">
                        <span className={`text-xs ${charCount > 0 && charCount < 20 ? "text-danger" : "text-ink-faint"}`}>
                            {charCount} / 5000{charCount > 0 && charCount < 20 && " — a bit more detail needed"}
                        </span>
                        <label className="flex items-center gap-2 text-xs text-ink-muted">
                            Matches
                            <select
                                value={topK}
                                onChange={(e) => setTopK(Number(e.target.value))}
                                className="rounded-input border border-line bg-surface-raised px-2 py-1 text-xs text-ink"
                            >
                                {TOP_K_OPTIONS.map((n) => (
                                    <option key={n} value={n}>{n}</option>
                                ))}
                            </select>
                        </label>
                    </div>

                    {error && (
                        <div className="mb-4 rounded-input border border-danger/30 bg-danger/10 px-4 py-3 text-sm text-danger">
                            {error}
                        </div>
                    )}

                    <button type="submit" disabled={!isValid || loading} className="btn-primary">
                        {loading ? "Searching prior art…" : "Run prior art search"}
                    </button>
                </form>
            </div>
        </div>
    );
}