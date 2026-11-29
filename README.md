# FTF Fabrik

Themenseiten Claudeweg (DE) und The AI Freeway (EN) der A.R FTF LTD.

- `site/` Website (Vercel): Verkaufsseiten, Gratis Pakete, Download Seiten, Rechtliches
- `produkte/` Quelltexte der digitalen Produkte
- `tools/` Generatoren für PDFs, Website, Zitat Karten, Highlights

## Fabrik
- `tools/produce.py` erzeugt pro Konto und Tag 3 Beiträge, 3 Reels, 3 Stories plus Zeitplan
- `tools/publish.py` veröffentlicht fällige Einträge über die Instagram Graph API (Secret `IG_TOKEN`)
- `.github/workflows/produce.yml` täglich 20:00 Berlin, `publish.yml` alle 30 Minuten
- `agents/chef.md` Verfassung und Tagesablauf des Chef Agenten
- `config/accounts.json` Konten, Zeiten, Instagram IDs
