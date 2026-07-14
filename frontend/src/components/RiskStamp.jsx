const RISK_STYLES = {
    LOW: "bg-success/10 text-success border-success/30",
    MEDIUM: "bg-warning/10 text-warning border-warning/30",
    HIGH: "bg-danger/10 text-danger border-danger/30",
};

export default function RiskStamp({ riskLevel }) {
    const styles = RISK_STYLES[riskLevel] || RISK_STYLES.MEDIUM;
    return <span className={`badge border ${styles}`}>{riskLevel} risk</span>;
}