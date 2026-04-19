# ZeddiHub — FTP Credential Recovery

> A Windows tool for recovering locally stored FTP credentials from popular FTP clients.  
> Available as a **standalone .exe** (no dependencies) and as a **Python script**.

---

## Download

Get the [latest release](https://github.com/ZeddiS/zeddihub_ftp_recovery/releases/latest):

| Version | File(s) | Requirement |
|---|---|---|
| **Standalone** | `ZeddiHub.FTP.Recovery.exe` | Nothing — just run it |
| **Python** | `ZeddiHub.FTP.Recovery.py` + `Launch ZeddiHub FTP Recovery.bat` | Python 3.10+ |

---

## Overview

**ZeddiHub FTP Credential Recovery** extracts and decrypts FTP login credentials stored by common Windows FTP clients. Designed for legitimate credential recovery on your own machine.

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

- Two identical versions — standalone .exe and Python script
- Bilingual interface — English / Czech, selected on first launch
- WASD and arrow key navigation + Enter / Esc
- Automatic detection and extraction from all supported clients
- Color-coded formatted table view
- Single entry detail view
- Selective export to `.txt` with security warning
- Manual WinSCP decryption mode (paste directly from registry)

---

## Requirements

| Version | Requirement |
|---|---|
| **Standalone .exe** | Windows 10 / 11 (64-bit) — nothing else needed |
| **Python script** | Windows 10 / 11 + Python 3.10+ — [python.org](https://python.org) |

---

## Quick Start

**Standalone (recommended)**
```
ZeddiHub.FTP.Recovery.exe
```
Double-click and run — no installation needed.

**Python version**
```
Launch ZeddiHub FTP Recovery.bat
```
Or directly:
```
pip install colorama
python ZeddiHub.FTP.Recovery.py
```

---

## Usage

### First launch

Select your language — saved to `zh_config.ini` next to the executable.

### Navigation

| Key | Action |
|---|---|
| `W` / `↑` | Move up |
| `S` / `↓` | Move down |
| `Enter` | Select |
| `Esc` | Exit |

### Menu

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

Select entries to export after confirming the security warning:

```
  all       all entries
  1,3,5     specific entries
  2-6       a range
```

### Manual WinSCP decryption

Registry path:
```
HKEY_CURRENT_USER\Software\Martin Prikryl\WinSCP 2\Sessions\<name>  →  Password
```

---

## Files

| File | Description |
|---|---|
| `ZeddiHub.FTP.Recovery.exe` | Standalone — no Python required |
| `ZeddiHub.FTP.Recovery.py` | Python script source |
| `Launch ZeddiHub FTP Recovery.bat` | Launcher for Python version |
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

> Nástroj pro obnovu lokálně uložených FTP přihlašovacích údajů z populárních FTP klientů.  
> K dispozici jako **standalone .exe** (bez závislostí) nebo **Python skript**.

---

## Stažení

Nejnovější release: [github.com/ZeddiS/zeddihub_ftp_recovery/releases](https://github.com/ZeddiS/zeddihub_ftp_recovery/releases/latest)

| Verze | Soubor(y) | Požadavek |
|---|---|---|
| **Standalone** | `ZeddiHub.FTP.Recovery.exe` | Nic — stačí spustit |
| **Python** | `ZeddiHub.FTP.Recovery.py` + `Launch ZeddiHub FTP Recovery.bat` | Python 3.10+ |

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
| `Esc` | Konec |

---

## Spuštění

**Standalone (doporučeno)**  
Stáhni `ZeddiHub.FTP.Recovery.exe` a spusť — nic dalšího není potřeba.

**Python verze**  
Dvojklik na `Launch ZeddiHub FTP Recovery.bat`.

---

## Bezpečnostní upozornění

Nástroj používej **výhradně na svém vlastním zařízení**.  
Exportované `.txt` soubory obsahují hesla v čitelné podobě — po použití je smaž.  
Autor neodpovídá za jakékoli zneužití.

---

## Odkazy

- Web: [zeddihub.eu](https://zeddihub.eu)
- GitHub: [github.com/ZeddiS/](https://github.com/ZeddiS/)
- ZeddiHub Tools Desktop: [github.com/ZeddiS/zeddihub-tools-desktop](https://github.com/ZeddiS/zeddihub-tools-desktop)
