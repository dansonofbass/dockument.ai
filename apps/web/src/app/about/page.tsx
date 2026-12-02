export default function About() {
  return (
    <article className="wrap section prose">
      <p className="eyebrow">ABOUT DOCKUMENT.AI</p>
      <h1 className="page-title">Built around the source.</h1>
      <p>
        dockument.ai is a local-first contract intelligence project. It connects
        structured findings to verifiable source text and keeps human review
        separate from machine predictions.
      </p>
      <h2>Scope and limitations</h2>
      <p>
        The deterministic baseline covers a limited set of categories. The
        registry describes all 41 CUAD categories; registry coverage is not
        evidence of extraction accuracy. Local Ollama and layout-aware parsing
        need separate dependencies and verification.
      </p>
      <h2>Licenses and attribution</h2>
      <p>
        Project source is MIT licensed. CUAD category definitions and
        annotations are attributed to The Atticus Project under CC BY 4.0.
        Underlying contracts have separate rights and are not redistributed
        here. Demo contracts are original synthetic fixtures.
      </p>
      <p>
        Qwen2.5 0.5B is the proposed Apache-2.0 model, subject to model-specific
        verification at installation. Docling is an optional dependency; its
        model and transitive licenses require review before distribution. FUNSD
        is disabled and is not downloaded or redistributed.
      </p>
      <h2>Source publication</h2>
      <p>
        The repository is prepared locally. A GitHub URL will be shown only
        after repository creation and push are verified.
      </p>
    </article>
  );
}
