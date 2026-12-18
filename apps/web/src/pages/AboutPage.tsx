export function AboutPage() {
  return (
    <div>
      <h2 style={{ margin: "0 0 0.5rem 0" }}>About PhishLens</h2>
      <div className="sn-card">
        PhishLens analyses suspicious messages using a supervised TF-IDF + Logistic Regression classifier (`v2.0.0`) and static URL heuristics. Risk bands are application-defined heuristics and never a guarantee of safety.
      </div>
    </div>
  );
}
