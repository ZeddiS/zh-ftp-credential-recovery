# ZeddiHub — FTP Credential Recovery

> A Windows command-line tool for recovering locally stored FTP credentials from popular FTP clients.

---

## Overview

**ZeddiHub FTP Credential Recovery** extracts and decrypts FTP login credentials stored by common Windows FTP clients. It is designed for legitimate credential recovery on your own machine — for example when you need to retrieve a forgotten password that your FTP client saved locally.

Part of the [ZeddiHub](https://zeddihub.eu) toolkit alongside [ZeddiHub Tools Desktop](https://github.com/ZeddiS/zeddihub-tools-desktop).

---

## Supported Clients

| Client | Storage | Decryption |
|---|---|---|
| **WinSCP** | Windows Registry (`HKCU\Software\Martin Prikryl\...`) | XOR obfuscation |
| **FileZilla** | `%APPDATA%\FileZilla\sitemanager.xml` / `recentservers.xml` | Base64 |
| **Total Commander** | `%APPDATA%\GHISLER\wincmd.ini` / `wcx_ftp.ini` | XOR obfuscation |

> Passwords protected by a **Master Password** or stored in the OS keychain cannot be recovered.

---

## Features

- Bilingual interface — English / Czech, selected on first launch
- WASD and arrow key navigation + Enter / Esc
- Automatic detection and extraction from all supported clients
- Color-coded formatted table view
- Single entry detail view
- Selective export to `.txt` with security warning
- Manual WinSCP decryption mode (paste directly from registry)
- No installation required

---

## Requirements

- Windows 10 or Windows 11 (64-bit)
- Python 3.10 or newer — [python.org](https://python.org)
- `colorama` — installed automatically by the launcher

---

## Quick Start

Download `ZeddiHub.FTP.Recovery.py` and `Launch ZeddiHub FTP Recovery.bat` from the [latest release](https://github.com/ZeddiS/zeddihub_ftp_recovery/releases/latest) and place them in the same folder.

**Double-click `Launch ZeddiHub FTP Recovery.bat`** — the launcher handles everything.

Or run directly:

```
pip install colorama
python ZeddiHub.FTP.Recovery.py
```

---

## Usage

### First launch

Select your language — the preference is saved to `zh_config.ini`.

### Navigation

| Key | Action |
|---|---|
| `W` / `↑` | Move up |
| `S` / `↓` | Move down |
| `Enter` | Select |
| `Esc` | Exit / Back |

### Menu options

```
  [1]  Extract credentials from all FTP clients
  [2]  View all entries
  [3]  View entry detail
  [4]  Export selected entries to .txt
  [5]  Manual WinSCP decryption
  [6]  Change language
  [7]  Credits
  [0]  Exit
```

### Export

After confirming the security warning, select entries to export:

```
  all       export all entries
  1,3,5     specific entries
  2-6       a range
```

### Manual WinSCP decryption

Paste an encrypted password string directly from the Windows Registry:

```
HKEY_CURRENT_USER\Software\Martin Prikryl\WinSCP 2\Sessions\<name>
                                                              Password
```

---

## Files

| File | Description |
|---|---|
| `ZeddiHub.FTP.Recovery.py` | Main script |
| `Launch ZeddiHub FTP Recovery.bat` | Windows launcher |
| `zh_config.ini` | Language preference (auto-generated) |

---

## Security Notice

Use this tool **only on your own device** to recover **your own credentials**.  
Exported `.txt` files contain passwords in plain text — delete them when done.  
The author accepts no liability for misuse.

---

## Links

- Website: [zeddihub.eu](https://zeddihub.eu)
- GitHub: [github.com/ZeddiS/](https://github.com/ZeddiS/)
- ZeddiHub Tools Desktop: [github.com/ZeddiS/zeddihub-tools-desktop](https://github.com/ZeddiS/zeddihub-tools-desktop)

---
---

# ZeddiHub — FTP Credential Recovery (Čeština)

> Nástroj příkazové řádky pro obnovu lokálně uložených FTP přihlašovacích údajů z populárních FTP klientů na Windows.

---

## Přehled

**ZeddiHub FTP Credential Recovery** extrahuje a dešifruje FTP přihlašovací údaje uložené běžnými FTP klienty na Windows. Určeno výhradně pro legitimní obnovu vlastních přihlašovacích údajů.

Součást ekosystému [ZeddiHub](https://zeddihub.eu) spolu s [ZeddiHub Tools Desktop](https://github.com/ZeddiS/zeddihub-tools-desktop).

---

## Podporované klienty

| Klient | Úložiště | Metoda |
|---|---|---|
| **WinSCP** | Windows Registry | XOR obfuskace |
| **FileZilla** | `%APPDATA%\FileZilla\*.xml` | Base64 |
| **Total Commander** | `%APPDATA%\GHISLER\*.ini` | XOR obfuskace |

> Hesla chráněná **Master heslem** nebo v systémovém klíčenkovém úložišti nelze obnovit.

---

## Ovládání

| Klávesa | Akce |
|---|---|
| `W` / `↑` | Nahoru |
| `S` / `↓` | Dolů |
| `Enter` | Vybrat |
| `Esc` | Zpět / Konec |

---

## Spuštění

Stáhni `ZeddiHub.FTP.Recovery.py` a `Launch ZeddiHub FTP Recovery.bat` z [nejnovějšího release](https://github.com/ZeddiS/zeddihub_ftp_recovery/releases/latest) do stejné složky.

**Dvojklik na `Launch ZeddiHub FTP Recovery.bat`** — spouštěč vše zařídí automaticky.

---

## Bezpečnostní upozornění

Nástroj používej **výhradně na svém vlastním zařízení** a pouze pro obnovu **vlastních přihlašovacích údajů**.  
Exportované `.txt` soubory obsahují hesla v čitelné podobě — po použití je smaž.  
Autor neodpovídá za jakékoli zneužití.

---

## Odkazy

- Web: [zeddihub.eu](https://zeddihub.eu)
- GitHub: [github.com/ZeddiS/](https://github.com/ZeddiS/)
- ZeddiHub Tools Desktop: [github.com/ZeddiS/zeddihub-tools-desktop](https://github.com/ZeddiS/zeddihub-tools-desktop)
