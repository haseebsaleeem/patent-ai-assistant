import { useEffect, useState } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import { getHistoryItem, searchPatents } from "../api/client";
import RiskStamp from "../components/RiskStamp";
import PatentCard from "../components/PatentCard";
import { Pencil, X, Loader2, RefreshCw } from "lucide-react";

export default function ResultsPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState("");
  const [researching, setResearching] = useState(false);
  const [editError, setEditError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    setIsEditing(false);
    getHistoryItem(id)
      .then((res) => !cancelled && setData(res))
      .catch(() => !cancelled && setError("Could not load this report. It may not exist."))
      .finally(() => !cancelled && setLoading(false));
    return () => { cancelled = true; };
  }, [id]);

  const startEditing = () => {
    setEditedText(data.idea_text);
    setEditError(null);
    setIsEditing(true);
  };

  const cancelEditing = () => {
    setIsEditing(false);
    setEditError(null);
  };

  const charCount = editedText.length;
  const isValidEdit = charCount >= 20 && charCount <= 5000;

  const handleResearch = async () => {
    if (!isValidEdit || researching) return;
    setResearching(true);
    setEditError(null);
    try {
      const topK = data?.matches?.length || 10;
      const result = await searchPatents(editedText, topK);
      navigate(`/results/${result.search_id}`);
    } catch (err) {
      setEditError(err?.response?.data?.detail || "Something went wrong while re-searching. Please try again.");
    } finally {
      setResearching(false);
    }
  };

  if (loading) {
    return <div className="mx-auto max-w-3xl px-6 py-16"><p className="text-sm text-ink-muted">Loading report…</p></div>;
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-3xl px-6 py-16">
        <p className="mb-4 text-danger">{error || "Report not found."}</p>
        <Link to="/" className="text-sm font-medium text-accent hover:text-accent-hover">Start a new search</Link>
      </div>
    );
  }

  const { idea_text, extracted_keywords, extracted_concepts, matches, novelty_report } = data;

  return (
    <div className="mx-auto max-w-3xl px-6 py-12">
      <div className="mb-10">
        <div className="mb-2 flex items-center justify-between">
          <span className="text-xs font-semibold text-ink-muted">Description submitted</span>
          {!isEditing && (
            <button
              onClick={startEditing}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-ink-muted transition-colors hover:text-accent"
            >
              <Pencil size={13} />
              Edit
            </button>
          )}
        </div>

        {!isEditing ? (
          <p className="mb-4 text-xl font-semibold leading-snug text-ink">{idea_text}</p>
        ) : (
          <div className="card mb-4 p-4">
            <textarea
              value={editedText}
              onChange={(e) => setEditedText(e.target.value)}
              rows={5}
              autoFocus
              className="input-field mb-2 resize-none"
            />
            <div className="mb-3 flex items-center justify-between">
              <span className={`text-xs ${charCount > 0 && charCount < 20 ? "text-danger" : "text-ink-faint"}`}>
                {charCount} / 5000{charCount > 0 && charCount < 20 && " — a bit more detail needed"}
              </span>
              <span className="text-xs text-ink-faint">Re-searching creates a new report</span>
            </div>

            {editError && (
              <div className="mb-3 rounded-input border border-danger/30 bg-danger/10 px-3 py-2 text-xs text-danger">
                {editError}
              </div>
            )}

            <div className="flex gap-2">
              <button
                onClick={handleResearch}
                disabled={!isValidEdit || researching}
                className="inline-flex items-center gap-1.5 rounded-input bg-accent px-4 py-2 text-xs font-semibold text-canvas transition-colors hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-40"
              >
                {researching ? (
                  <>
                    <Loader2 size={13} className="animate-spin" />
                    Searching…
                  </>
                ) : (
                  <>
                    <RefreshCw size={13} />
                    Save &amp; re-search
                  </>
                )}
              </button>
              <button
                onClick={cancelEditing}
                disabled={researching}
                className="inline-flex items-center gap-1.5 rounded-input border border-line px-4 py-2 text-xs font-medium text-ink-muted transition-colors hover:text-ink disabled:opacity-40"
              >
                <X size={13} />
                Cancel
              </button>
            </div>
          </div>
        )}

        <div className="mb-1.5 text-xs font-semibold text-ink-muted">Keywords</div>
        <div className="mb-4 flex flex-wrap gap-2">
          {extracted_keywords.map((kw, i) => <span key={i} className="chip">{kw}</span>)}
        </div>

        {extracted_concepts?.length > 0 && (
          <>
            <div className="mb-1.5 text-xs font-semibold text-ink-muted">Technical concepts</div>
            <div className="flex flex-wrap gap-2">
              {extracted_concepts.map((c, i) => <span key={i} className="chip">{c}</span>)}
            </div>
          </>
        )}
      </div>

      <div className="card mb-12 p-6">
        <div className="mb-4 flex items-start justify-between gap-4">
          <h2 className="text-xl font-bold text-ink">Novelty Assessment</h2>
          <RiskStamp riskLevel={novelty_report.risk_level} />
        </div>

        <div className="mb-4 flex items-baseline gap-2">
          <span className="font-mono text-3xl font-bold text-accent">{Math.round(novelty_report.novelty_score)}</span>
          <span className="text-xs uppercase tracking-wide text-ink-muted">/ 100 novelty score</span>
        </div>

        <p className="mb-4 text-sm leading-relaxed text-ink-muted">{novelty_report.summary}</p>

        {novelty_report.closest_prior_art && (
          <div className="mb-4">
            <div className="mb-1 text-xs font-semibold text-ink-muted">Closest prior art</div>
            <p className="text-sm text-ink">{novelty_report.closest_prior_art}</p>
          </div>
        )}

        {novelty_report.innovation_areas?.length > 0 && (
          <div>
            <div className="mb-2 text-xs font-semibold text-ink-muted">Potential innovation areas</div>
            <ul className="list-inside list-disc space-y-1 text-sm text-ink">
              {novelty_report.innovation_areas.map((area, i) => <li key={i}>{area}</li>)}
            </ul>
          </div>
        )}
      </div>

      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-xl font-bold text-ink">Matching Prior Art</h2>
        <span className="text-xs text-ink-faint">{matches.length} results</span>
      </div>

      {matches.length === 0 ? (
        <div className="card p-6 text-sm text-ink-muted">No sufficiently similar patents were found in the searched corpus.</div>
      ) : (
        <div className="space-y-5">
          {matches.map((match, i) => <PatentCard key={match.publication_number} match={match} index={i} />)}
        </div>
      )}

      <div className="mt-12 flex gap-6">
        <Link to="/" className="text-sm font-medium text-accent hover:text-accent-hover">Start a new search</Link>
        <Link to="/history" className="text-sm font-medium text-accent hover:text-accent-hover">View search history</Link>
      </div>
    </div>
  );
}