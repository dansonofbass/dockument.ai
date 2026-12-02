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
        evidence of extraction accuracy. Real local Ollama, Docling/Tesseract
        OCR and PostgreSQL flows are verified within the documented scope.
        Model quality and broader contract evaluation remain experimental.
      </p>
      <h2>Licenses and attribution</h2>
      <p>
        Project source is MIT licensed. CUAD category definitions and
        annotations are attributed to The Atticus Project under CC BY 4.0.
        Underlying contracts have separate rights and are not redistributed
        here. Demo contracts are original synthetic fixtures.
      </p>
      <p>
        Qwen2.5 0.5B is the verified local Apache-2.0 model. Docling and its
        optional model assets have separate notices recorded in the repository.
        Ubuntu and Ubuntu Mono use the Ubuntu Font Licence. FUNSD
        is disabled and is not downloaded or redistributed.
      </p>
      <h2>Source publication</h2>
      <p>
        Source, measured reports and bilingual guides are published at{' '}
        <a href="https://github.com/dansonofbass/dockument.ai">dansonofbass/dockument.ai</a>.
        Original contracts, model weights and private checkpoints are excluded.
      </p>
    </article>
  );
}
