from pathlib import Path

p = Path("README.md")
s = p.read_text()
s = s.replace(
    "**No public project repository or public demo URL is claimed.**",
    "**No public GitHub project repository is claimed.** Public synthetic demonstration: https://dockument-ai-contracts.elegantninja256.chatgpt.site (Sites publication succeeded; external route probe returned 403 in this execution environment).",
)
p.write_text(s)
docs = sorted(Path("docs").glob("*.md"))
adrs = sorted(Path("docs/adr").glob("*.md"))
fa = sorted(Path("docs/fa").glob("*.md"))
s = "# Documentation index\n\nStart with PROJECT_STATUS and QUICKSTART. Phase 1 remains incomplete; read the limitations before presenting a demo.\n\n## Engineering guides\n\n"
s += "\n".join(f"- [{p.stem}]({p.name})" for p in docs if p.name != "INDEX.md")
s += "\n\n## Decisions\n\n" + "\n".join(f"- [{p.stem}](adr/{p.name})" for p in adrs)
s += "\n\n## Persian learning guides\n\n" + "\n".join(f"- [{p.stem}](fa/{p.name})" for p in fa)
Path("docs/INDEX.md").write_text(s + "\n", encoding="utf-8")
