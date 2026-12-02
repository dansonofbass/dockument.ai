from pathlib import Path

docs = sorted(Path("docs").glob("*.md"))
adrs = sorted(Path("docs/adr").glob("*.md"))
fa = sorted(Path("docs/fa").glob("*.md"))
s = "# Documentation index\n\nStart with PROJECT_STATUS and QUICKSTART. Phase 1 remains incomplete; read the limitations before presenting a demo.\n\n## Engineering guides\n\n"
s += "\n".join(f"- [{p.stem}]({p.name})" for p in docs if p.name != "INDEX.md")
s += "\n\n## Decisions\n\n" + "\n".join(f"- [{p.stem}](adr/{p.name})" for p in adrs)
s += "\n\n## Persian learning guides\n\n" + "\n".join(f"- [{p.stem}](fa/{p.name})" for p in fa)
Path("docs/INDEX.md").write_text(s + "\n", encoding="utf-8")
