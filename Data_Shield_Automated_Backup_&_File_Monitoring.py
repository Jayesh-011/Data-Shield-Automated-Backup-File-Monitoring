###############################################################
# Project        : Data Shield – Automated Backup & File Monitoring
# Description    : Periodically backs up a source directory, copies only
#                  new/updated files, zips the backup, and emails the report.
# Author         : Jayesh Mahendra Patil
# Date           : 14 February 2025
###############################################################

# Command Line Input / Imports
import time
import sys
import os
import schedule
import shutil
import hashlib
import zipfile
from email.message import EmailMessage
import smtplib
from dotenv import load_dotenv

# Load environment variables from .env file (email credentials, etc.)
load_dotenv()


###############################################################
# Function Name  : EmailLog
# Description    : Reads the given file and sends it as an email attachment
#                  using SMTP credentials from environment variables.
# Parameters     : Path (str)     - Absolute path of the file to attach
#                  FileName (str) - File name to use in the email attachment
# Returns        : None
###############################################################
def EmailLog(Path, FileName):

    # Open the file in binary mode so it can be attached as-is
    f = open(Path, "rb")

    # Read the content of the file in binary format
    content = f.read()

    # Create an email message object
    message = EmailMessage()
    message["From"] = os.environ["SENDER_EMAIL"]
    message["To"] = os.environ["RECEIVER_EMAIL"]
    message["Subject"] = "System Backup Report"

    # Set the plain text body of the email
    message.set_content(
        "Please find the attached file. It is the report of the routine system backup."
    )

    # Attach the backup ZIP file as an application/zip attachment
    message.add_attachment(
        content,
        maintype="application",
        subtype="zip",
        filename=FileName
    )

    # Connect to Gmail SMTP using SSL on port 465
    smtp = smtplib.SMTP_SSL("smtp.gmail.com", 465)

    # Login using credentials from environment variables
    smtp.login(os.environ["SENDER_EMAIL"], os.environ["SENDER_PASSWORD"])

    # Send the composed message
    smtp.send_message(message)

    # Close the SMTP connection and file
    smtp.quit()
    f.close()


###############################################################
# Function Name  : make_zip
# Description    : Creates a timestamped ZIP archive of the given folder
#                  and stores it inside the Backup_Zips directory.
# Parameters     : folder (str) - Name/path of the folder to be zipped
# Returns        : str - Absolute path to the created ZIP file
###############################################################
def make_zip(folder):
    # Create a timestamp string for uniqueness in the ZIP filename
    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")

    # Folder where all zip files will be stored
    zip_dump_folder = "Backup_Zips"

    # Create the zip dump folder if it does not exist
    if not os.path.isdir(zip_dump_folder):
        os.mkdir(zip_dump_folder)

    # Build ZIP file name based on folder name and timestamp
    zip_name = folder + "_" + timestamp + ".zip"

    # Open the zip file in write mode with compression
    zobj = zipfile.ZipFile(
        os.path.join(zip_dump_folder, zip_name),
        "w",
        zipfile.ZIP_DEFLATED
    )

    # Walk through the folder tree to add files
    for root, dirs, files in os.walk(folder):
        for file in files:
            full_path = os.path.join(root, file)
            # Relative path determines the folder structure inside the ZIP
            relative = os.path.relpath(full_path, folder)

            # Add the file to the ZIP under its relative path
            zobj.write(full_path, relative)

    # Close the ZIP file to finalize it
    zobj.close()

    # Return the full path to the created ZIP file
    return os.path.join(zip_dump_folder, zip_name)


###############################################################
# Function Name  : Calculate_hash
# Description    : Computes the MD5 checksum of the file at the given path,
#                  used to detect changes between source and backup.
# Parameters     : path (str) - Path to the file whose checksum is needed
# Returns        : str - Hex digest (checksum) of the file contents
###############################################################
def Calculate_hash(path):
    # Create an MD5 hash object
    hobj = hashlib.md5()

    # Open the file in binary mode
    fobj = open(path, "rb")

    while True:
        # Read the file in chunks of 1024 bytes
        Data = fobj.read(1024)
        # Break on EOF
        if not Data:
            break
        else:
            # Update the hash with the current chunk
            hobj.update(Data)

    # Close the file
    fobj.close()

    # Return the hex representation of the hash
    return hobj.hexdigest()


###############################################################
# Function Name  : BackupFiles
# Description    : Mirrors the source directory into the destination directory
#                  by copying only new or modified files (based on checksum).
# Parameters     : Source (str)      - Directory to be backed up
#                  Destination (str) - Backup directory where files are stored
# Returns        : list - List of relative paths for files that were copied
###############################################################
def BackupFiles(Source, Destination):
    # Track which files were actually copied/updated during this run
    copied_files = []

    print("Creating the Backup folder for the Backup process")

    # Create the backup directory if it does not exist
    os.makedirs(Destination, exist_ok=True)

    # Walk the source directory tree
    for root, dirs, files in os.walk(Source):
        for file in files:
            src_path = os.path.join(root, file)

            # Relative path from the Source root, used to mirror structure
            relative = os.path.relpath(src_path, Source)
            dest_path = os.path.join(Destination, relative)

            # Ensure that the destination subdirectory exists
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)

            # Copy the file if it is new or if content has changed
            if (not os.path.exists(dest_path)) or (
                Calculate_hash(src_path) != Calculate_hash(dest_path)
            ):
                shutil.copy2(src_path, dest_path)
                copied_files.append(relative)

    # Return list of all files that were copied in this backup run
    return copied_files


###############################################################
# Function Name  : DataShieldStart
# Description    : Coordinates a single backup cycle:
#                  - Copies updated files
#                  - Creates a ZIP of the backup
#                  - Emails the ZIP as an attachment
# Parameters     : Source (str) - Source directory to back up (default "Data")
# Returns        : None
###############################################################
def DataShieldStart(Source="Data"):
    Border = "-" * 53
    BackupName = "Backup"

    # Optionally print start information (currently commented out)
    # print(Border)
    # print("Backup Process Started successfully at :", time.ctime())
    # print(Border)

    # Perform the backup to the Backup directory
    files = BackupFiles(Source, BackupName)

    # Create a ZIP archive of the backup folder
    zip_file = make_zip(BackupName)

    # Send the created ZIP file via email
    EmailLog(zip_file, os.path.basename(zip_file))

    # Optionally print completion information (currently commented out)
    # print(Border)
    # print("Backup Completed Successfully")
    # print("Files Copied :", len(files))
    # print("Zip file gets created :", zip_file)
    # print(Border)


###############################################################
# Function Name  : main
# Description    : Entry point of the script. Handles command-line arguments,
#                  shows help/usage, and starts the scheduler that triggers
#                  periodic backups.
# Usage          :
#   1) Help :
#      ScriptName.py --h
#   2) Usage :
#      ScriptName.py --u
#   3) Start backup with scheduling :
#      ScriptName.py <TimeInterval> <SourceDirectory>
# Parameters     : None (uses sys.argv)
# Returns        : None
###############################################################
def main():

    Border = "-" * 68
    print(Border)
    print("-------Data Shield– Automated Backup & File Monitoring System-------")
    print(Border)

    # Case 1: Single argument (help / usage / invalid)
    if len(sys.argv) == 2:
        # Help option: describe what the script does
        if sys.argv[1] == "--h" or sys.argv[1] == "--H":
            print("This script is used to :")
            print("1 : Takes auto backup at given time")
            print("2 : Backup only new and updated files")
            print("3 : Create an archieve of the backup periodically")

        # Usage option: show how to run the script
        elif sys.argv[1] == "--u" or sys.argv[1] == "--U":
            print("Use the automation script as :")
            print("Scriptname.py TimeInterval SourceDirectory ")
            print("TimeInterval : The time in minutes for periodic scheduling")
            print("DirectoryName : The name of directory to be backed up")

        # Any other single argument is considered invalid
        else:
            print("Unable to proceed as there is no such option")
            print("Please use --h or --u to get more details")

    # Case 2: Two additional arguments -> time interval and source directory
    # Example: python Demo.py 5 Demo
    elif len(sys.argv) == 3:
        # Optional debug prints (commented out)
        # print("Inside projects logic")
        # print("Time interval : ", sys.argv[1])
        # print("Source Name : ", sys.argv[2])

        # Apply the scheduler
        # NOTE: currently configured to run every N seconds for testing.
        #       For production-style behavior, you might change to minutes.
        schedule.every(int(sys.argv[1])).seconds.do(
            DataShieldStart, sys.argv[2]
        )

        print(Border)
        print("Data Shield System Started Successfully")
        # print("Time interval in minutes :", sys.argv[1])
        print("Press Ctrl + C to stop the execution")
        print(Border)

        # Wait indefinitely and run scheduled jobs when due
        while True:
            schedule.run_pending()
            time.sleep(1)

    # Case 3: Any other number of arguments is invalid
    else:
        print("Invalid number of command line arguments")
        print("Unable to proceed as there is no such option")
        print("Please use --h or --u to get more details")

    print(Border)
    print("--------- Thank You for using our script ------------")
    print(Border)


# Standard Python entry point
if __name__ == "__main__":
    main()