# Data Shield – Automated Backup, Archiving & Email Reporting

**Data Shield** is a Python-based automation tool that periodically backs up a source directory, copies only new or modified files, creates timestamped ZIP archives, and emails those archives as backup reports.[file:5] It is designed as a simple, scriptable solution for routine backups and basic file monitoring on a single machine.

---

## Key features

- 🔁 **Scheduled automatic backups**  
  Runs backups at a fixed interval using a lightweight scheduler.

- 🧩 **Incremental synchronization**  
  Only new or changed files are copied from the source to the backup directory, detected via MD5 checksums.

- 📦 **Timestamped ZIP archives**  
  Each backup run produces a ZIP archive in a dedicated `Backup_Zips` folder, with names including date and time.

- ✉️ **Email delivery of backup archives**  
  The generated ZIP file is sent as an email attachment using SMTP credentials loaded from environment variables.

- 📁 **Directory structure preserved**  
  The backup folder mirrors the original directory hierarchy of the source.

---

## How it works

1. The script walks through the **source directory** and compares files with their counterparts in the **backup directory**.
2. New or modified files (based on MD5 checksum differences) are copied into the backup directory, preserving the folder structure.
3. After copying, the backup directory is zipped into a timestamped archive inside `Backup_Zips/`.
4. The ZIP file is attached to an email and sent to the configured recipient.
5. A scheduler repeats this process at the configured time interval until the script is stopped.

---

## Requirements

- Python 3.x
- A Gmail account (or other SMTP provider with similar settings)
- Environment variables or a `.env` file providing:
  - `SENDER_EMAIL`
  - `SENDER_PASSWORD` (for app password / SMTP password)
  - `RECEIVER_EMAIL`

Python dependencies (see `requirements.txt`):

- `schedule`
- `python-dotenv`

Standard library modules used:

- `time`, `sys`, `os`, `shutil`, `hashlib`, `zipfile`
- `smtplib`, `email.message.EmailMessage`

Install Python dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment configuration

Create a `.env` file in the same directory as the script:

```env
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password_or_smtp_password
RECEIVER_EMAIL=recipient_email@example.com
```

> For Gmail, you typically need to use an **App Password** instead of your main account password.

---

## Usage

From the directory containing the script:

### 1. Show help

```bash
python Data_Shield.py --h
```

This prints a short description of what the script does.

### 2. Show usage instructions

```bash
python Data_Shield.py --u
```

This shows the expected arguments and how to run the script.

### 3. Start automated backup with scheduling

```bash
python Data_Shield.py <TimeInterval> <SourceDirectory>
```

- `TimeInterval` – Time interval for scheduling (currently interpreted as **seconds** in the script’s scheduler).
- `SourceDirectory` – The directory to be backed up.

Example (runs every 60 seconds):

```bash
python Data_Shield.py 60 Data
```

This will:

- Ensure a `Backup` directory exists.
- Copy only new or changed files from `Data/` into `Backup/`.
- Create a ZIP file in `Backup_Zips/` with a timestamped name.
- Email that ZIP file to the configured recipient.
- Repeat the process every 60 seconds until you press `Ctrl + C`.

---

## Project structure

```text
Data_Shield.py               # Main backup + email automation script
.env                         # Environment variables (emails / passwords)
Backup/                      # Mirrored backup directory (auto-created)
Backup_Zips/                 # Timestamped backup archives (auto-created)
Data/                        # Example source directory (user-defined)
```

You can change `Data` to any source directory name you want when invoking the script.

---

## Notes and considerations

- **Security**: Do not commit your `.env` file or real credentials to version control. Use `.gitignore` to exclude it.
- **Email size limits**: Large backups may exceed email attachment limits; for big datasets, consider a different transport.
- **Scheduling unit**: The script currently schedules backups in **seconds** for easier testing. For real use, you may want to switch to minutes or hours.
- **Disk usage**: Ensure adequate storage for both the `Backup/` folder and the ZIP archives in `Backup_Zips/`.

---

## Possible enhancements

- Automatic cleanup of old ZIP files based on a retention policy
- Support for multiple source directories in a single configuration
- Optional logging to a text file or external log aggregator
- Integration with cloud storage (e.g., upload ZIP to S3, Drive, etc.)

---

## License

This project is intended for educational and personal automation use.  
If you adapt or extend it, consider documenting your changes and sharing improvements with others.