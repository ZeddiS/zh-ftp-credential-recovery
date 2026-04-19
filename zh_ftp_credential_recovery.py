#!/usr/bin/env python3
"""
ZeddiHub – FTP Credential Recovery
zh_ftp_credential_recovery.py  v1.0.0

Extracts and decrypts FTP credentials stored by:
  WinSCP       (Windows Registry, XOR obfuscation)
  FileZilla    (XML sitemanager / recentservers, Base64)
  TotalCmd     (wincmd.ini / wcx_ftp.ini, XOR obfuscation)
"""

from __future__ import annotations
import os, sys, re, base64, configparser
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass

try:
    import winreg
    HAS_WINREG = True
except ImportError:
    HAS_WINREG = False

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False
    class _D:
        def __getattr__(self, _): return ""
    Fore = Style = _D()  # type: ignore[assignment]


# ══════════════════════════════════════════════════════════════════════
#  COLOR / BOX PRIMITIVES
# ══════════════════════════════════════════════════════════════════════

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[mGKH]")

def vis(s: str) -> int:
    """Visible character count – strips ANSI escape codes before measuring."""
    return len(ANSI_RE.sub("", s))

def clr(text, *codes) -> str:
    if not HAS_COLOR or not codes:
        return str(text)
    return "".join(codes) + str(text) + Style.RESET_ALL

# W = visible width of content between the ║ borders.  Total line = W+2.
W = 72

def _b(ch: str) -> str:
    return clr(ch, Fore.CYAN, Style.BRIGHT)

def box_top(title: str = "") -> None:
    if title:
        tlen  = len(title) + 2           # +2 for spaces around title
        left  = (W - tlen) // 2
        right = W - tlen - left
        body  = "═" * left + f" {title} " + "═" * right
    else:
        body = "═" * W
    print(_b("╔") + _b(body) + _b("╗"))

def box_bot() -> None:
    print(_b("╚") + _b("═" * W) + _b("╝"))

def box_sep() -> None:
    print(_b("╠") + _b("═" * W) + _b("╣"))

def box_row(text: str = "") -> None:
    inner = "  " + text
    pad   = max(0, W - vis(inner))
    print(_b("║") + inner + " " * pad + _b("║"))

def box_kv(key: str, val: str, kc=Fore.YELLOW, vc=Fore.WHITE) -> None:
    box_row(clr(f"{key:<13}", kc) + clr(val, vc))

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")

# ── Status line helpers ───────────────────────────────────────────────
def info(m: str) -> None: print(clr(f"  ℹ  {m}", Fore.CYAN))
def ok_(m: str)  -> None: print(clr(f"  ✔  {m}", Fore.GREEN, Style.BRIGHT))
def warn(m: str) -> None: print(clr(f"  ⚠  {m}", Fore.YELLOW))
def err_(m: str) -> None: print(clr(f"  ✖  {m}", Fore.RED, Style.BRIGHT))

# ── Input helpers ─────────────────────────────────────────────────────
def ask_yn(question: str) -> bool:
    while True:
        ans = input(clr(f"\n  ❯ {question} [Y/N]: ", Fore.YELLOW, Style.BRIGHT)).strip().upper()
        if ans == "Y": return True
        if ans == "N": return False

def ask(question: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    return input(clr(f"\n  ❯ {question}{hint}: ", Fore.YELLOW, Style.BRIGHT)).strip()

def pause(label: str = "") -> None:
    input(clr(f"\n  ↵  {label or t('enter_cont')}", Fore.CYAN))


# ══════════════════════════════════════════════════════════════════════
#  LANGUAGE SYSTEM
# ══════════════════════════════════════════════════════════════════════

_LANG: str = "en"
_CFG_PATH = Path(__file__).parent / "zh_config.ini"

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # Warning
        "warn_title":   "! WARNING — READ BEFORE CONTINUING !",
        "warn_l1":      "This tool extracts FTP credentials stored on this computer",
        "warn_l2":      "by FTP clients: WinSCP · FileZilla · Total Commander",
        "warn_l3":      "",
        "warn_l4":      "  • Use ONLY on your own device.",
        "warn_l5":      "  • Never share extracted credentials with third parties.",
        "warn_l6":      "  • Saving to a .txt file is a SECURITY RISK.",
        "warn_l7":      "  • The author is not liable for any misuse of this tool.",
        "warn_l8":      "",
        "warn_l9":      "By continuing you confirm you own this device and are using",
        "warn_l10":     "this tool legally and responsibly.",
        "warn_q":       "I confirm — Continue?",
        "warn_abort":   "Aborted by user.",
        # Menu
        "menu_title":   "Main Menu",
        "menu_1":       "Extract credentials from all FTP clients",
        "menu_2":       "View entry detail",
        "menu_3":       "Export selected entries to .txt",
        "menu_4":       "Manual WinSCP decryption",
        "menu_5":       "Change language",
        "menu_0":       "Exit",
        "menu_choice":  "Select option",
        # Table
        "tbl_found":    "Entries found: {n}",
        "col_num":      "#",
        "col_client":   "Client",
        "col_name":     "Name / Host",
        "col_port":     "Port",
        "col_user":     "Username",
        "col_pass":     "Password",
        "pwd_empty":    "(empty)",
        "pwd_encoded":  "[encoded]",
        # Detail
        "det_title":    "Entry Detail  #{n}",
        "det_client":   "Client",
        "det_name":     "Name",
        "det_host":     "Host",
        "det_port":     "Port",
        "det_proto":    "Protocol",
        "det_user":     "Username",
        "det_pass":     "Password",
        "det_empty":    "(empty)",
        # Export
        "exp_title":    "Export — Security Warning",
        "exp_w1":       "DANGER:",
        "exp_w2":       "  Saving passwords to a .txt file is a SECURITY RISK.",
        "exp_w3":       "  The file will contain credentials in plain readable form.",
        "exp_w4":       "  Never share it or upload it to cloud / shared storage!",
        "exp_q":        "Are you sure you want to export?",
        "exp_avail":    "Available entries",
        "exp_pick":     'Enter numbers (e.g. "1,3,5-8" or "all")',
        "exp_fname":    "Filename",
        "exp_saved":    "Exported {n} entries  →  {path}",
        "exp_cancel":   "Export cancelled.",
        "exp_nosel":    "No valid selection.",
        "exp_nodata":   "Run extraction first (option 1).",
        "exp_err":      "Cannot write file: {e}",
        # Manual decrypt
        "man_title":    "Manual WinSCP Decryption",
        "man_info":     r"Registry: HKCU\Software\Martin Prikryl\WinSCP 2\Sessions\<name>",
        "man_enc":      "Encrypted password (from registry)",
        "man_host":     "Hostname       (optional, Enter to skip)",
        "man_user":     "Username       (optional, Enter to skip)",
        "man_res":      "Decrypted password",
        # Misc
        "extracting":   "Scanning...",
        "done_n":       "Extracted {n} entries.",
        "no_entries":   "No entries found.",
        "enter_cont":   "Press Enter to continue",
        "bad_opt":      "Invalid option.",
        "bad_num":      "Invalid entry number.",
        "det_ask":      "Entry number",
        "lang_changed": "Language changed to English.",
        "lang_title":   "Language",
        "lang_1":       "[1]  English",
        "lang_2":       "[2]  Čeština",
        "lang_select":  "Select / Zvolte [1/2]",
    },
    "cs": {
        # Warning
        "warn_title":   "! VAROVÁNÍ — PŘEČTI PŘED POKRAČOVÁNÍM !",
        "warn_l1":      "Tento nástroj extrahuje FTP přihlašovací údaje uložené",
        "warn_l2":      "na tomto PC FTP klienty: WinSCP · FileZilla · Total Cmd",
        "warn_l3":      "",
        "warn_l4":      "  • Používej VÝHRADNĚ na svém vlastním zařízení.",
        "warn_l5":      "  • Nesdílej získané přihlašovací údaje s třetími stranami.",
        "warn_l6":      "  • Uložení do .txt souboru je BEZPEČNOSTNÍ RIZIKO.",
        "warn_l7":      "  • Autor neodpovídá za jakékoli zneužití tohoto nástroje.",
        "warn_l8":      "",
        "warn_l9":      "Pokračováním potvrzuješ, že vlastníš toto zařízení a",
        "warn_l10":     "nástroj používáš legálně a odpovědně.",
        "warn_q":       "Potvrzuji a chci pokračovat?",
        "warn_abort":   "Operace zrušena uživatelem.",
        # Menu
        "menu_title":   "Hlavní menu",
        "menu_1":       "Extrahovat přihlašovací údaje ze všech FTP klientů",
        "menu_2":       "Zobrazit detail záznamu",
        "menu_3":       "Exportovat vybrané záznamy do .txt",
        "menu_4":       "Ruční dešifrování WinSCP",
        "menu_5":       "Změnit jazyk",
        "menu_0":       "Konec",
        "menu_choice":  "Zvolte možnost",
        # Table
        "tbl_found":    "Nalezeno záznamů: {n}",
        "col_num":      "#",
        "col_client":   "Klient",
        "col_name":     "Název / Host",
        "col_port":     "Port",
        "col_user":     "Uživatel",
        "col_pass":     "Heslo",
        "pwd_empty":    "(prázdné)",
        "pwd_encoded":  "[kódováno]",
        # Detail
        "det_title":    "Detail záznamu #{n}",
        "det_client":   "Klient",
        "det_name":     "Název",
        "det_host":     "Host",
        "det_port":     "Port",
        "det_proto":    "Protokol",
        "det_user":     "Uživatel",
        "det_pass":     "Heslo",
        "det_empty":    "(prázdné)",
        # Export
        "exp_title":    "Export — Bezpečnostní varování",
        "exp_w1":       "NEBEZPEČÍ:",
        "exp_w2":       "  Uložení hesel do .txt souboru je BEZPEČNOSTNÍ RIZIKO.",
        "exp_w3":       "  Soubor bude obsahovat přihlašovací údaje v čitelné formě.",
        "exp_w4":       "  Nikdy nesdílej ani neukládej na cloud / sdílená úložiště!",
        "exp_q":        "Opravdu chceš exportovat?",
        "exp_avail":    "Dostupné záznamy",
        "exp_pick":     'Zadej čísla záznamů (př. "1,3,5-8" nebo "all")',
        "exp_fname":    "Název souboru",
        "exp_saved":    "Exportováno {n} záznamů  →  {path}",
        "exp_cancel":   "Export zrušen.",
        "exp_nosel":    "Žádný platný výběr.",
        "exp_nodata":   "Nejprve spusť extrakci (možnost 1).",
        "exp_err":      "Nelze zapsat soubor: {e}",
        # Manual decrypt
        "man_title":    "Ruční dešifrování WinSCP",
        "man_info":     r"Registr: HKCU\Software\Martin Prikryl\WinSCP 2\Sessions\<název>",
        "man_enc":      "Zašifrované heslo (z registru)",
        "man_host":     "Hostname       (nepovinné, Enter pro přeskočení)",
        "man_user":     "Username       (nepovinné, Enter pro přeskočení)",
        "man_res":      "Dešifrované heslo",
        # Misc
        "extracting":   "Probíhá skenování...",
        "done_n":       "Extrahováno {n} záznamů.",
        "no_entries":   "Žádné záznamy nebyly nalezeny.",
        "enter_cont":   "Stiskni Enter pro pokračování",
        "bad_opt":      "Neplatná volba.",
        "bad_num":      "Neplatné číslo záznamu.",
        "det_ask":      "Číslo záznamu",
        "lang_changed": "Jazyk změněn na češtinu.",
        "lang_title":   "Jazyk / Language",
        "lang_1":       "[1]  English",
        "lang_2":       "[2]  Čeština",
        "lang_select":  "Select / Zvolte [1/2]",
    },
}

def t(key: str, **kw) -> str:
    s = STRINGS.get(_LANG, STRINGS["en"]).get(key, f"[{key}]")
    return s.format(**kw) if kw else s

def load_lang() -> None:
    global _LANG
    if not _CFG_PATH.exists():
        return
    cfg = configparser.RawConfigParser()
    cfg.read(_CFG_PATH, encoding="utf-8")
    _LANG = cfg.get("settings", "language", fallback="en")

def save_lang(lang: str) -> None:
    global _LANG
    _LANG = lang
    cfg = configparser.RawConfigParser()
    cfg["settings"] = {"language": lang}
    with open(_CFG_PATH, "w", encoding="utf-8") as f:
        cfg.write(f)

def first_run_lang() -> None:
    """Show language picker on first launch (config file absent)."""
    clear()
    print()
    box_top("ZeddiHub · Language Selection")
    box_row()
    box_row(clr("  [1]  English", Fore.WHITE, Style.BRIGHT))
    box_row(clr("  [2]  Čeština", Fore.WHITE, Style.BRIGHT))
    box_row()
    box_bot()
    while True:
        ch = input(clr("\n  ❯ Select / Zvolte [1/2]: ", Fore.YELLOW, Style.BRIGHT)).strip()
        if ch == "1": save_lang("en"); return
        if ch == "2": save_lang("cs"); return

def change_lang() -> None:
    clear()
    print()
    box_top(t("lang_title"))
    box_row()
    box_row(clr(t("lang_1"), Fore.WHITE, Style.BRIGHT))
    box_row(clr(t("lang_2"), Fore.WHITE, Style.BRIGHT))
    box_row()
    box_bot()
    while True:
        ch = input(clr(f"\n  ❯ {t('lang_select')}: ", Fore.YELLOW, Style.BRIGHT)).strip()
        if ch == "1": save_lang("en"); break
        if ch == "2": save_lang("cs"); break
    ok_(t("lang_changed"))
    pause()


# ══════════════════════════════════════════════════════════════════════
#  DATA MODEL
# ══════════════════════════════════════════════════════════════════════

@dataclass
class FTPEntry:
    index:    int
    client:   str
    name:     str
    host:     str
    port:     str
    username: str
    password: str
    protocol: str = "FTP"


# ══════════════════════════════════════════════════════════════════════
#  HEADER / WARNING
# ══════════════════════════════════════════════════════════════════════

LOGO = [
    "   ███████╗██╗  ██╗    ███████╗████████╗██████╗ ",
    "      ███╔╝██║  ██║    ██╔════╝╚══██╔══╝██╔══██╗",
    "     ███╔╝ ███████║    █████╗     ██║   ██████╔╝ ",
    "    ███╔╝  ██╔══██║    ██╔══╝     ██║   ██╔═══╝  ",
    "   ███████╗██║  ██║    ██║        ██║   ██║       ",
    "   ╚══════╝╚═╝  ╚═╝    ╚═╝        ╚═╝   ╚═╝       ",
]

def print_header() -> None:
    clear()
    box_top()
    box_row()
    for line in LOGO:
        box_row(clr(line, Fore.YELLOW, Style.BRIGHT))
    box_row()
    box_sep()
    box_row(
        clr("FTP Credential Recovery", Fore.WHITE, Style.BRIGHT) +
        clr("  ·  v1.0.0  ·  WinSCP · FileZilla · Total Commander", Fore.CYAN)
    )
    box_bot()
    print()

def show_warning() -> bool:
    print_header()
    box_top(t("warn_title"))
    box_row()
    for key in [f"warn_l{i}" for i in range(1, 11)]:
        text = t(key)
        if text:
            box_row(clr(text, Fore.YELLOW if key in ("warn_l1","warn_l2") else Fore.WHITE))
        else:
            box_row()
    box_row()
    box_bot()
    return ask_yn(t("warn_q"))


# ══════════════════════════════════════════════════════════════════════
#  WINSCP  (Registry XOR obfuscation)
# ══════════════════════════════════════════════════════════════════════

_WS_MAGIC = 0xA3
_WS_FLAG  = 0xFF

def _ws_byte(text: str, pos: int) -> int:
    raw = (int(text[pos], 16) << 4) | int(text[pos + 1], 16)
    return (~raw & 0xFF) ^ _WS_MAGIC

def _decrypt_winscp(enc: str, host: str, user: str) -> str:
    if not enc:
        return ""
    try:
        pos  = 0
        flag = _ws_byte(enc, pos); pos += 2
        if flag == _WS_FLAG:
            pos += 2
            length = _ws_byte(enc, pos); pos += 2
        else:
            length = flag
        skip = _ws_byte(enc, pos); pos += 2
        pos += skip * 2
        result = "".join(chr(_ws_byte(enc, pos + i * 2)) for i in range(length))
        if flag == _WS_FLAG:
            result = result[len(host + user):]
        return result
    except Exception:
        return ""

def _reg_str(key, name: str) -> str:
    try:
        v, _ = winreg.QueryValueEx(key, name)
        return str(v)
    except Exception:
        return ""

def extract_winscp() -> list[FTPEntry]:
    if not HAS_WINREG:
        return []
    entries: list[FTPEntry] = []
    try:
        root = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                              r"Software\Martin Prikryl\WinSCP 2\Sessions")
    except Exception:
        return entries
    i = 0
    while True:
        try:
            name = winreg.EnumKey(root, i); i += 1
        except OSError:
            break
        try:
            sk      = winreg.OpenKey(root, name)
            host    = _reg_str(sk, "HostName")
            user    = _reg_str(sk, "UserName")
            enc_pwd = _reg_str(sk, "Password")
            port    = _reg_str(sk, "PortNumber") or "22"
            proto   = _reg_str(sk, "FSProtocol") or "SFTP"
            pwd     = _decrypt_winscp(enc_pwd, host, user) if enc_pwd else ""
            sk.Close()
            entries.append(FTPEntry(0, "WinSCP", name, host, port, user, pwd, proto))
        except Exception:
            pass
    root.Close()
    return entries


# ══════════════════════════════════════════════════════════════════════
#  FILEZILLA  (XML, Base64)
# ══════════════════════════════════════════════════════════════════════

_FZ_PROTO = {"0": "FTP", "1": "SFTP", "3": "FTPS", "4": "FTPES", "6": "STORJ"}

def _fz_decode(raw: str) -> str:
    try:
        return base64.b64decode(raw).decode("utf-8", errors="replace")
    except Exception:
        return raw

def _parse_fz_xml(path: Path) -> list[FTPEntry]:
    entries: list[FTPEntry] = []
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return entries

    def recurse(node: ET.Element) -> None:
        for child in node:
            if child.tag == "Server":
                host  = (child.findtext("Host") or "").strip()
                port  = (child.findtext("Port") or "21").strip()
                user  = (child.findtext("User") or "").strip()
                name  = (child.findtext("Name") or host).strip()
                proto_raw = (child.findtext("Protocol") or "0").strip()
                proto = _FZ_PROTO.get(proto_raw, "FTP")
                pass_el = child.find("Pass")
                pwd = ""
                if pass_el is not None:
                    raw = (pass_el.text or "").strip()
                    pwd = _fz_decode(raw) if pass_el.get("encoding") == "base64" else raw
                entries.append(FTPEntry(0, "FileZilla", name, host, port, user, pwd, proto))
            recurse(child)

    recurse(root)
    return entries

def extract_filezilla() -> list[FTPEntry]:
    fz_dir = Path(os.environ.get("APPDATA", "")) / "FileZilla"
    entries: list[FTPEntry] = []
    for fname in ("sitemanager.xml", "recentservers.xml"):
        p = fz_dir / fname
        if p.exists():
            entries.extend(_parse_fz_xml(p))
    return entries


# ══════════════════════════════════════════════════════════════════════
#  TOTAL COMMANDER  (INI, XOR obfuscation)
# ══════════════════════════════════════════════════════════════════════

def _decrypt_tc(encoded: str) -> str:
    """XOR decode: each byte ^ ((0x59 + i*3) & 0xFF)."""
    if not encoded:
        return ""
    try:
        data   = bytes.fromhex(encoded)
        result = "".join(chr(b ^ ((0x59 + i * 3) & 0xFF)) for i, b in enumerate(data))
        if all(32 <= ord(c) < 127 for c in result):
            return result
    except Exception:
        pass
    return f"[encoded: {encoded}]"

def _tc_ini_candidates() -> list[Path]:
    appdata = Path(os.environ.get("APPDATA", ""))
    paths = [
        appdata / "GHISLER" / "wincmd.ini",
        appdata / "GHISLER" / "wcx_ftp.ini",
    ]
    for drive in ("C:", "D:", "E:"):
        paths += [
            Path(f"{drive}/TotalCmd/wincmd.ini"),
            Path(f"{drive}/TotalCommander/wincmd.ini"),
            Path(f"{drive}/Windows/wincmd.ini"),
        ]
    return [p for p in paths if p.exists()]

def extract_total_commander() -> list[FTPEntry]:
    entries: list[FTPEntry] = []
    for ini_path in _tc_ini_candidates():
        cfg = configparser.RawConfigParser()
        for enc in ("utf-8", "cp1250", "latin-1"):
            try:
                cfg.read(ini_path, encoding=enc)
                break
            except Exception:
                continue
        i = 1
        while True:
            sec = f"FTP_{i}"
            if not cfg.has_section(sec):
                break
            host = cfg.get(sec, "host",     fallback="")
            user = cfg.get(sec, "user",     fallback="")
            pwd  = cfg.get(sec, "password", fallback="")
            port = cfg.get(sec, "port",     fallback="21")
            name = cfg.get(sec, "name",     fallback=host)
            if host:
                entries.append(FTPEntry(0, "TotalCmd", name, host, port, user,
                                        _decrypt_tc(pwd) if pwd else "", "FTP"))
            i += 1
    return entries


# ══════════════════════════════════════════════════════════════════════
#  COLLECTOR
# ══════════════════════════════════════════════════════════════════════

def collect_all() -> list[FTPEntry]:
    all_entries: list[FTPEntry] = []
    for fn in (extract_winscp, extract_filezilla, extract_total_commander):
        try:
            all_entries.extend(fn())
        except Exception as ex:
            warn(f"{fn.__name__}: {ex}")
    for idx, e in enumerate(all_entries, 1):
        e.index = idx
    return all_entries


# ══════════════════════════════════════════════════════════════════════
#  TABLE DISPLAY
# ══════════════════════════════════════════════════════════════════════

#  Column widths must satisfy:
#    2 (indent) + sum(WIDTHS) + (len(WIDTHS)-1)*2 (separators) <= W
#  => 2 + 60 + 10 = 72 == W  ✓
COL_KEYS  = ["col_num", "col_client", "col_name", "col_port", "col_user", "col_pass"]
WIDTHS    = [3, 8, 17, 4, 12, 16]
COL_COLORS = [Fore.CYAN, Fore.CYAN, Fore.GREEN, Fore.WHITE, Fore.MAGENTA, Fore.RED]

def _table_row(vals: list[str], colors: list | None = None) -> str:
    parts = []
    for i, (v, w) in enumerate(zip(vals, WIDTHS)):
        cell = str(v)[:w].ljust(w)
        col  = (colors[i] if colors and i < len(colors) else Fore.WHITE)
        parts.append(clr(cell, col))
    return "  ".join(parts)

def display_entries(entries: list[FTPEntry]) -> None:
    print_header()
    box_top(t("tbl_found", n=len(entries)))
    box_row()
    # Header row
    hdr = _table_row([t(k) for k in COL_KEYS],
                     [Fore.YELLOW] * len(COL_KEYS))
    box_row(clr(hdr, Style.BRIGHT))
    # Separator
    box_row(clr("  ".join("─" * w for w in WIDTHS), Fore.CYAN))
    # Data rows
    for e in entries:
        label = f"{e.name[:8]}/{e.host}" if e.name != e.host else e.host
        pwd   = e.password if e.password else t("pwd_empty")
        box_row(_table_row(
            [str(e.index), e.client, label, e.port, e.username, pwd],
            COL_COLORS
        ))
    box_row()
    box_bot()
    print()


# ══════════════════════════════════════════════════════════════════════
#  DETAIL VIEW
# ══════════════════════════════════════════════════════════════════════

def display_detail(e: FTPEntry) -> None:
    print()
    box_top(t("det_title", n=e.index))
    box_row()
    box_kv(t("det_client"),  e.client,                    Fore.YELLOW, Fore.CYAN)
    box_kv(t("det_name"),    e.name,                      Fore.YELLOW, Fore.WHITE)
    box_kv(t("det_host"),    e.host,                      Fore.YELLOW, Fore.GREEN)
    box_kv(t("det_port"),    e.port,                      Fore.YELLOW, Fore.WHITE)
    box_kv(t("det_proto"),   e.protocol,                  Fore.YELLOW, Fore.WHITE)
    box_kv(t("det_user"),    e.username,                  Fore.YELLOW, Fore.MAGENTA)
    box_kv(t("det_pass"),    e.password or t("det_empty"),Fore.YELLOW, Fore.RED)
    box_row()
    box_bot()


# ══════════════════════════════════════════════════════════════════════
#  EXPORT TO TXT
# ══════════════════════════════════════════════════════════════════════

def _parse_selection(raw: str, max_idx: int) -> list[int]:
    selected: set[int] = set()
    for part in raw.replace(" ", "").split(","):
        if part.lower() in ("all", "vse", "všechny", "*"):
            selected.update(range(1, max_idx + 1))
        elif "-" in part:
            a, _, b = part.partition("-")
            try:
                selected.update(range(int(a), int(b) + 1))
            except ValueError:
                pass
        else:
            try:
                selected.add(int(part))
            except ValueError:
                pass
    return sorted(i for i in selected if 1 <= i <= max_idx)

def export_to_txt(entries: list[FTPEntry]) -> None:
    if not entries:
        warn(t("exp_nodata")); return

    print()
    box_top(t("exp_title"))
    box_row()
    box_row(clr(t("exp_w1"), Fore.RED, Style.BRIGHT))
    for key in ("exp_w2", "exp_w3", "exp_w4"):
        box_row(clr(t(key), Fore.YELLOW))
    box_row()
    box_bot()

    if not ask_yn(t("exp_q")):
        warn(t("exp_cancel")); return

    print()
    box_top(t("exp_avail"))
    for e in entries:
        label = f"{e.name} ({e.host})" if e.name != e.host else e.host
        box_row(clr(f"[{e.index:>2}]  {e.client:<10}  {label}", Fore.WHITE))
    box_bot()

    raw_sel = ask(t("exp_pick"))
    sel_ids = _parse_selection(raw_sel, len(entries))
    if not sel_ids:
        err_(t("exp_nosel")); return

    selected = [e for e in entries if e.index in sel_ids]

    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    def_name = f"ftp_credentials_{ts}.txt"
    fname    = ask(t("exp_fname"), def_name) or def_name
    if not fname.endswith(".txt"):
        fname += ".txt"
    out = Path.cwd() / fname

    lines = [
        "=" * 60,
        "  ZeddiHub FTP Credential Recovery  —  Export",
        f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 60,
        "",
        "  ! WARNING: This file contains credentials in plain text.",
        "  ! Keep it secure and delete it when no longer needed.",
        "",
        "=" * 60,
    ]
    for e in selected:
        lines += [
            "",
            f"  [{e.index}]  {e.client}  —  {e.name}",
            f"  {'─' * 50}",
            f"  Host:      {e.host}",
            f"  Port:      {e.port}",
            f"  Protocol:  {e.protocol}",
            f"  Username:  {e.username}",
            f"  Password:  {e.password or '(empty)'}",
        ]
    lines += [
        "",
        "=" * 60,
        f"  Total exported: {len(selected)} entries",
        "=" * 60,
    ]
    try:
        out.write_text("\n".join(lines), encoding="utf-8")
        ok_(t("exp_saved", n=len(selected), path=out))
    except Exception as ex:
        err_(t("exp_err", e=ex))


# ══════════════════════════════════════════════════════════════════════
#  MANUAL WINSCP DECRYPT
# ══════════════════════════════════════════════════════════════════════

def manual_decrypt() -> None:
    print()
    box_top(t("man_title"))
    box_row()
    box_row(clr(t("man_info"), Fore.CYAN))
    box_row()
    box_bot()
    enc  = ask(t("man_enc"))
    host = ask(t("man_host"))
    user = ask(t("man_user"))
    result = _decrypt_winscp(enc, host, user)
    print()
    box_top(t("man_res"))
    box_row(clr(result or t("det_empty"), Fore.RED, Style.BRIGHT))
    box_bot()


# ══════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ══════════════════════════════════════════════════════════════════════

_MENU = [
    ("1", "menu_1"),
    ("2", "menu_2"),
    ("3", "menu_3"),
    ("4", "menu_4"),
    ("5", "menu_5"),
    ("0", "menu_0"),
]

def print_menu(entries: list[FTPEntry]) -> None:
    if entries:
        display_entries(entries)
    else:
        print_header()
    box_top(t("menu_title"))
    box_row()
    for key, label_key in _MENU:
        sep = clr("  │  ", Fore.CYAN)
        box_row(clr(f"  [{key}]", Fore.YELLOW, Style.BRIGHT) + sep + clr(t(label_key), Fore.WHITE))
    box_row()
    box_bot()


def main() -> None:
    if not _CFG_PATH.exists():
        first_run_lang()
    else:
        load_lang()

    if not show_warning():
        print()
        warn(t("warn_abort"))
        sys.exit(0)

    entries: list[FTPEntry] = []

    while True:
        print_menu(entries)
        choice = ask(t("menu_choice"))

        if choice == "1":
            print()
            info(t("extracting"))
            entries = collect_all()
            print()
            if entries:
                ok_(t("done_n", n=len(entries)))
            else:
                warn(t("no_entries"))
            pause()

        elif choice == "2":
            if not entries:
                warn(t("exp_nodata"))
            else:
                raw = ask(t("det_ask"))
                try:
                    e = next(e for e in entries if e.index == int(raw))
                    display_detail(e)
                except (StopIteration, ValueError):
                    err_(t("bad_num"))
            pause()

        elif choice == "3":
            export_to_txt(entries)
            pause()

        elif choice == "4":
            manual_decrypt()
            pause()

        elif choice == "5":
            change_lang()

        elif choice == "0":
            print()
            ok_("ZeddiHub — Goodbye!")
            break

        else:
            warn(t("bad_opt"))
            pause()


if __name__ == "__main__":
    main()
