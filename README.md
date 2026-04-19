# ZeddiHub — FTP Credential Recovery

> **A command-line tool for recovering locally stored FTP credentials from popular FTP clients on Windows.**

---

## Overview

**ZeddiHub FTP Credential Recovery** extracts and decrypts FTP login credentials stored by common Windows FTP clients. It is designed for legitimate credential recovery on your own machine — for example, when you need to retrieve a forgotten password that your FTP client saved locally.

This tool is part of the [ZeddiHub](https://zeddis.xyz) toolkit ecosystem.

---

## Supported Clients

| Client | Storage Location | Decryption Method |
|---|---|---|
| **WinSCP** | Windows Registry (`HKCU\Software\Martin Prikryl\...`) | XOR obfuscation (documented algorithm) |
| **FileZilla** | `%APPDATA%\FileZilla\sitemanager.xml` / `recentservers.xml` | Base64 encoded |
| **Total Commander** | `%APPDATA%\GHISLER\wincmd.ini` / `wcx_ftp.ini` | XOR obfuscation |

> **Note:** Passwords protected by a **Master Password** (WinSCP) or stored in an OS keychain cannot be recovered by this tool.

---

## Features

- Interactive bilingual interface (English / Czech) with language selection on first launch
- Automatic detection and extraction from all supported FTP clients
- Credential table with color-coded, formatted output
- Detailed single-entry view
- Selective export to `.txt` with security warning and entry picker
- Manual WinSCP password decryption mode (paste directly from registry)
- No installation required — single Python script + launcher

---

## Requirements

- Windows 10 or Windows 11 (64-bit)
- Python 3.10 or newer — [python.org](https://python.org)
- `colorama` package — installed automatically by the launcher

---

## Quick Start

**Option A — Double-click launcher (recommended)**

```
zh_ftp_credential_recovery.bat
```

The launcher will verify Python, install `colorama` if missing, and start the tool.

**Option B — Run directly**

```bash
pip install colorama
python zh_ftp_credential_recovery.py
```

---

## Usage

### First launch

On first launch, the tool asks you to select your preferred language (English or Czech). This preference is saved to `zh_config.ini` next to the script.

### Main menu

```
  [1]  Extract credentials from all FTP clients
  [2]  View entry detail
  [3]  Export selected entries to .txt
  [4]  Manual WinSCP decryption
  [5]  Change language
  [0]  Exit
```

### Option 1 — Extract

Scans all supported FTP clients and displays a formatted table:

```
  #    Client    Name / Host       Port  Username      Password
  ---  --------  -----------------  ----  ------------  ----------------
  1    WinSCP    MyServer / srv.c…  22    admin         MySecretPass
  2    FileZilla ftp.example.com    21    user@mail.com hunter2
```

### Option 3 — Export to .txt

After confirming the security warning, you can select which entries to export:

```
  Enter numbers (e.g. "1,3,5-8" or "all")
```

The exported `.txt` file is saved to the current working directory with a timestamped filename.

### Option 4 — Manual WinSCP decryption

Paste an encrypted password string copied directly from the Windows Registry and optionally provide the associated hostname and username for accurate decryption.

Registry path:
```
HKEY_CURRENT_USER\Software\Martin Prikryl\WinSCP 2\Sessions\<session_name>
Value: Password
```

---

## Security Notice

- Use this tool **only on your own device** and **only to recover your own credentials**.
- Exported `.txt` files contain passwords in **plain text** — store and delete them responsibly.
- The author accepts no liability for misuse of this tool.

---

## Files

| File | Description |
|---|---|
| `zh_ftp_credential_recovery.py` | Main Python script |
| `zh_ftp_credential_recovery.bat` | Windows launcher (auto-installs colorama) |
| `zh_config.ini` | Language preference (auto-generated on first run) |

---

## Links

- Website: [zeddis.xyz](https://zeddis.xyz)
- ZeddiHub Tools Desktop: [github.com/ZeddiS/zeddihub-tools-desktop](https://github.com/ZeddiS/zeddihub-tools-desktop)

---

---

# ZeddiHub — FTP Credential Recovery (Čeština)

> **Nástroj příkazové řádky pro obnovu lokálně uložených FTP přihlašovacích údajů z populárních FTP klientů na Windows.**

---

## Přehled

**ZeddiHub FTP Credential Recovery** extrahuje a dešifruje FTP přihlašovací údaje uložené běžnými FTP klienty na Windows. Nástroj je určen výhradně pro legitimní obnovu přihlašovacích údajů na vlastním zařízení — například pokud potřebuješ získat zapomenuté heslo, které si FTP klient uložil lokálně.

Tento nástroj je součástí ekosystému nástrojů [ZeddiHub](https://zeddis.xyz).

---

## Podporované klienty

| Klient | Umístění dat | Metoda dešifrování |
|---|---|---|
| **WinSCP** | Windows Registry (`HKCU\Software\Martin Prikryl\...`) | XOR obfuskace (zdokumentovaný algoritmus) |
| **FileZilla** | `%APPDATA%\FileZilla\sitemanager.xml` / `recentservers.xml` | Base64 kódování |
| **Total Commander** | `%APPDATA%\GHISLER\wincmd.ini` / `wcx_ftp.ini` | XOR obfuskace |

> **Poznámka:** Hesla chráněná **Master heslem** (WinSCP) nebo uložená v systémovém klíčenkovém úložišti tímto nástrojem nelze obnovit.

---

## Funkce

- Interaktivní dvojjazyčné rozhraní (angličtina / čeština) s výběrem jazyka při prvním spuštění
- Automatická detekce a extrakce ze všech podporovaných FTP klientů
- Tabulka přihlašovacích údajů s barevně formátovaným výstupem
- Detailní zobrazení jednotlivého záznamu
- Selektivní export do `.txt` s bezpečnostním varováním a výběrem záznamů
- Ruční režim dešifrování WinSCP (vložení přímo z registru)
- Nevyžaduje instalaci — jeden Python skript + spouštěč

---

## Požadavky

- Windows 10 nebo Windows 11 (64-bit)
- Python 3.10 nebo novější — [python.org](https://python.org)
- Balíček `colorama` — spouštěč ho nainstaluje automaticky

---

## Rychlý start

**Možnost A — Dvojklik na spouštěč (doporučeno)**

```
zh_ftp_credential_recovery.bat
```

**Možnost B — Přímé spuštění**

```bash
pip install colorama
python zh_ftp_credential_recovery.py
```

---

## Bezpečnostní upozornění

- Nástroj používej **výhradně na svém vlastním zařízení** a **pouze pro obnovu vlastních přihlašovacích údajů**.
- Exportované soubory `.txt` obsahují hesla v **čitelné (plaintext) podobě** — zacházej s nimi odpovědně a po použití je smaž.
- Autor neodpovídá za jakékoli zneužití tohoto nástroje.

---

## Soubory

| Soubor | Popis |
|---|---|
| `zh_ftp_credential_recovery.py` | Hlavní Python skript |
| `zh_ftp_credential_recovery.bat` | Windows spouštěč (automaticky instaluje colorama) |
| `zh_config.ini` | Preference jazyka (generuje se automaticky při prvním spuštění) |

---

## Odkazy

- Web: [zeddis.xyz](https://zeddis.xyz)
- ZeddiHub Tools Desktop: [github.com/ZeddiS/zeddihub-tools-desktop](https://github.com/ZeddiS/zeddihub-tools-desktop)
