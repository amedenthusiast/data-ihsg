"""Explicit connection test. No portfolio contents or credentials are printed."""
import json
import os
import sys
import gspread
from rs15_alert import send

def main():
    try:
        book = gspread.service_account_from_dict(json.loads(os.environ["BOT_SA_JSON"]),
            scopes=["https://www.googleapis.com/auth/spreadsheets"]).open_by_key(os.environ["BOT_SHEET_ID"])
        sheet = book.worksheet("Sheet1")
        ledger = book.worksheet("RS15")
        assert sheet.row_values(1)[11:15] == ["Status","Match Time (WIB)","Alert ID","Alert State"]
        assert ledger.acell("C1").value == "Stop"
        ledger.update_cell(1, 3, "Stop")
        assert ledger.acell("C1").value == "Stop"
    except Exception as exc:
        print("Google Sheets read/write FAILED:", type(exc).__name__)
        return 1
    print("Google Sheets read/write OK")
    try:
        send("[Trading Bot] Uji koneksi berhasil", "Email uji dari GitHub Actions, melalui Apps Script. Bukan sinyal transaksi. Akses baca/tulis Google Sheets berhasil. Run "+os.environ.get("GITHUB_RUN_ID","manual")+"")
    except Exception as exc:
        print("Email queue FAILED:",type(exc).__name__)
        return 1
    print("Email queued; delivery must be verified in RS15 Email")
    return 0

if __name__=="__main__":
    sys.exit(main())
