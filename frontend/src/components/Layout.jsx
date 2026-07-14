import { Link, useLocation } from "react-router-dom";

export default function Layout({ children }) {
    const location = useLocation();

    const navLink = (to, label) => {
        const active = location.pathname === to;
        return (
            <Link
                to={to}
                className={`rounded-input px-3 py-2 text-sm font-medium transition-colors ${active ? "bg-surface-raised text-ink" : "text-ink-muted hover:text-ink"
                    }`}
            >
                {label}
            </Link>
        );
    };

    return (
        <div className="flex min-h-screen flex-col bg-canvas">
            <header className="sticky top-0 z-10 border-b border-line bg-canvas/90 backdrop-blur">
                <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
                    <Link to="/" className="flex items-center gap-2.5">
                        <div className="flex h-8 w-8 items-center justify-center rounded-input border border-accent/30 bg-accent/15">
                            <span className="font-mono text-xs font-bold text-accent">PA</span>
                        </div>
                        <span className="font-display font-bold text-ink">Prior Art Assistant</span>
                    </Link>
                    <nav className="flex gap-2">
                        {navLink("/", "New Search")}
                        {navLink("/history", "History")}
                    </nav>
                </div>
            </header>
            <main className="flex-1">{children}</main>
            <footer className="border-t border-line py-6">
                <div className="mx-auto max-w-5xl px-6 text-xs text-ink-faint">
                    Results are generated from a local demo corpus and AI analysis — not a substitute for a professional prior-art search.
                </div>
            </footer>
        </div>
    );
}