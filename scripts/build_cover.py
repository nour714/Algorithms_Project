"""Build a stunning, standalone 1-page A4 Cover Page PDF (docs/Cover_Page.pdf)
matching the exact deep-navy + teal + Inter visual identity of the presentation,
with a clickable GitHub repository button/link.
"""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / "docs" / "_cover_tmp.html"
OUT_PDF = ROOT / "docs" / "Cover_Page.pdf"

UNIVERSITY = "Kafrelsheikh University"
FACULTY = "Faculty of Artificial Intelligence"
COURSE = "Algorithms"
DOCTOR = "Dr. Fatma M. Talaat"
REPO_URL = "https://github.com/nour714/Algorithms_Project"

HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
@page {{
  size: A4 portrait;
  margin: 0;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 210mm;
  height: 297mm;
  font-family: "Inter", "Segoe UI", Arial, sans-serif;
  background: #f1f5f9;
  color: #0f172a;
  overflow: hidden;
}}
.page {{
  width: 210mm;
  height: 297mm;
  display: flex;
  flex-direction: column;
  background: #ffffff;
  position: relative;
}}
/* Top Hero Header */
.hero {{
  background: linear-gradient(135deg, #060b17 0%, #0f1d36 60%, #103242 100%);
  color: #ffffff;
  padding: 28mm 22mm 24mm 22mm;
  position: relative;
  overflow: hidden;
  border-bottom: 4pt solid #0d9488;
}}
.hero::before {{
  content: "";
  position: absolute;
  top: -55mm;
  right: -45mm;
  width: 130mm;
  height: 130mm;
  border-radius: 50%;
  border: 1.2pt solid rgba(45, 212, 191, 0.22);
  box-shadow: 0 0 0 18mm rgba(45, 212, 191, 0.04), 0 0 0 36mm rgba(45, 212, 191, 0.02);
}}
.uni-block {{
  text-align: center;
  margin-bottom: 18mm;
  position: relative;
  z-index: 1;
}}
.uni-name {{
  font-size: 15pt;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: #f8fafc;
}}
.fac-name {{
  font-size: 11.5pt;
  font-weight: 500;
  color: #5eead4;
  margin-top: 3pt;
  letter-spacing: 0.03em;
}}
.divider-sm {{
  width: 34mm;
  height: 1.8pt;
  background: #0d9488;
  margin: 8mm auto 0 auto;
  border-radius: 2pt;
}}
.pill {{
  display: inline-block;
  background: rgba(13, 148, 136, 0.18);
  border: 0.9pt solid #2dd4bf;
  color: #99f6e4;
  font-size: 8.5pt;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  padding: 4pt 13pt;
  border-radius: 20pt;
  margin-bottom: 9pt;
}}
.title-wrap {{
  text-align: center;
  position: relative;
  z-index: 1;
}}
h1 {{
  font-size: 25pt;
  font-weight: 800;
  line-height: 1.2;
  letter-spacing: -0.02em;
  color: #ffffff;
  margin-bottom: 7pt;
}}
.subtitle {{
  font-size: 11.5pt;
  font-weight: 400;
  color: #cbd5e1;
}}

/* Body Section */
.content {{
  padding: 16mm 22mm 14mm 22mm;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.info-grid {{
  display: flex;
  gap: 10mm;
  margin-bottom: 11mm;
}}
.info-card {{
  flex: 1;
  background: #f8fafc;
  border: 0.8pt solid #e2e8f0;
  border-top: 2.5pt solid #0f172a;
  border-radius: 6pt;
  padding: 9pt 12pt;
  text-align: center;
}}
.info-card.teal {{
  border-top-color: #0d9488;
}}
.info-label {{
  font-size: 7.8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #64748b;
  margin-bottom: 3pt;
}}
.info-value {{
  font-size: 12.5pt;
  font-weight: 700;
  color: #0f172a;
}}

/* Team Table */
.section-head {{
  font-size: 9pt;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: #0d9488;
  margin-bottom: 6pt;
  text-align: center;
}}
.team-card {{
  background: #ffffff;
  border: 0.8pt solid #cbd5e1;
  border-radius: 7pt;
  overflow: hidden;
  margin-bottom: 11mm;
}}
table {{
  width: 100%;
  border-collapse: collapse;
}}
th {{
  background: #0f172a;
  color: #ffffff;
  font-size: 8.5pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 7.5pt 12pt;
  text-align: left;
}}
th.num, td.num {{
  text-align: center;
  width: 11%;
}}
td {{
  font-size: 10pt;
  padding: 8pt 12pt;
  border-bottom: 0.6pt solid #e2e8f0;
  color: #1e293b;
}}
tr:nth-child(even) td {{
  background: #f8fafc;
}}
tr:last-child td {{
  border-bottom: none;
}}
td.name {{
  font-weight: 600;
  color: #0f172a;
}}
td.role {{
  font-size: 9pt;
  color: #475569;
}}

/* Clickable GitHub Repository Card */
.repo-card {{
  display: block;
  text-decoration: none;
  background: linear-gradient(135deg, #0b1120 0%, #102a38 100%);
  border: 1.2pt solid #0d9488;
  border-radius: 8pt;
  padding: 12pt 16pt;
  text-align: center;
  color: #ffffff;
}}
.repo-kicker {{
  font-size: 7.8pt;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #5eead4;
  margin-bottom: 4pt;
}}
.repo-url {{
  font-family: "Consolas", "Courier New", monospace;
  font-size: 11pt;
  font-weight: 700;
  color: #ffffff;
  text-decoration: underline;
  text-underline-offset: 3pt;
}}
.repo-hint {{
  font-size: 8pt;
  color: #94a3b8;
  margin-top: 3pt;
}}

/* Footer */
.footer {{
  text-align: center;
  font-size: 8.5pt;
  color: #64748b;
  padding-top: 8pt;
  border-top: 0.6pt solid #e2e8f0;
}}
</style>
</head>
<body>
<div class="page">
  <div class="hero">
    <div class="uni-block">
      <div class="uni-name">{UNIVERSITY}</div>
      <div class="fac-name">{FACULTY}</div>
      <div class="divider-sm"></div>
    </div>
    <div class="title-wrap">
      <div class="pill">Course Project &bull; Topic #15</div>
      <h1>Bytes vs. Code Points in Arabic UTF-8</h1>
      <div class="subtitle">An Experimental Study of Exact String Matching Algorithms</div>
    </div>
  </div>

  <div class="content">
    <div>
      <div class="info-grid">
        <div class="info-card">
          <div class="info-label">Course</div>
          <div class="info-value">{COURSE}</div>
        </div>
        <div class="info-card teal">
          <div class="info-label">Supervised By</div>
          <div class="info-value">{DOCTOR}</div>
        </div>
      </div>

      <div class="section-head">Prepared By &mdash; Team Members</div>
      <div class="team-card">
        <table>
          <thead>
            <tr>
              <th class="num">#</th>
              <th>Student Name</th>
              <th>Assigned Role</th>
            </tr>
          </thead>
          <tbody>
            <tr><td class="num">1</td><td class="name">Nour El-Din Wael Abdelraouf Mohamed</td><td class="role">Naive, KMP &amp; Correctness Oracle</td></tr>
            <tr><td class="num">2</td><td class="name">Yasser Walid Abdelgawad Elmahdy</td><td class="role">Boyer&ndash;Moore&ndash;Horspool (BMH)</td></tr>
            <tr><td class="num">3</td><td class="name">Ibrahim Abdelsalam Mahmoud</td><td class="role">Aho&ndash;Corasick &amp; Memory Profiling</td></tr>
            <tr><td class="num">4</td><td class="name">Nasr El-Din Ibrahim Elsayed</td><td class="role">Tanzil Corpora &amp; STL Baselines</td></tr>
            <tr><td class="num">5</td><td class="name">John Asaad Ghabrial</td><td class="role">Benchmark Harness &amp; Statistics</td></tr>
          </tbody>
        </table>
      </div>

      <a class="repo-card" href="{REPO_URL}">
        <div class="repo-kicker">GitHub Source Code &amp; Deliverables Repository</div>
        <div class="repo-url">{REPO_URL}</div>
        <div class="repo-hint">Click the link above to open the public repository directly</div>
      </a>
    </div>

    <div class="footer">
      Academic Year 2026 / 2027 &nbsp;&bull;&nbsp; Experimental Algorithmics Project &nbsp;&bull;&nbsp; Topic #15: Exact String Matching on Arabic
    </div>
  </div>
</div>
</body>
</html>
"""

def main():
    HTML_PATH.write_text(HTML, encoding="utf-8")
    browser = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(browser):
        browser = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        "--virtual-time-budget=3000",
        f"--print-to-pdf={OUT_PDF}",
        HTML_PATH.resolve().as_uri(),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    HTML_PATH.unlink(missing_ok=True)
    print(f"Saved {OUT_PDF} ({OUT_PDF.stat().st_size / 1024:.1f} KB)")

if __name__ == "__main__":
    main()
