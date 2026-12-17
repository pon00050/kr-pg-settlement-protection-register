# PG settlement money in Korea: the rule and what each firm says · PG 정산자금 보호 현황

Site: https://pon00050.github.io/kr-pg-settlement-protection-register/

From 2026-12-17, Korean payment gateways (PG, 전자지급결제대행업자) must hold merchants' settlement money outside the
firm, with a bank trust, a bank deposit or a guarantee insurer. They must also tell merchants how it is protected. This
repository holds:
- a summary of the rule, built from the law texts (전자금융거래법 and its 시행령);
- a register of what 50 PGs state in their own notices, read on 2026-12-17, with a link to each notice.

Every value is the firm's own dated statement. None is a finding about compliance. Nothing here is legal advice.

## Files
- `docs/`: the website (GitHub Pages).
- `data/register.csv`: one row per firm. Columns: custodian, method as written, stated share, stated as-of date,
  notice title and URL, read date.
- `data/counts.json`: the counts shown on the site.
- `code/verify_public.py`: re-check everything. Standard library only.
  - `python3 code/verify_public.py` checks the file fingerprints and recomputes every count from the CSV.
  - `python3 code/verify_public.py --fetch` re-reads each firm's notice page.
- `SHA256SUMS.txt`: fingerprints of the files above.

## Corrections and additions
A firm is missing, or has posted a newer notice? E-mail pon00050@gmail.com with the firm's own notice URL. Corrections
are logged on the site's "Method & limits" page.

## Licence
Text and data: CC BY 4.0 (`LICENSE`). Code: MIT (`LICENSE-CODE`).
