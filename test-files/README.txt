FILE X-RAY SAFE TEST PACK
=========================

All files in this folder are harmless demonstrations. They contain no malware.

1. 01-safe-control.pdf
   A genuine PDF. Expected result: PDF, risk 0, LOW.

2. 02-critical-disguised.pdf
   Plain text beginning with MZ but named .pdf.
   Expected result: extension mismatch, risk 80, CRITICAL.

3. 03-double-extension.jpg.exe
   Plain text beginning with MZ and a deceptive double extension.
   Expected result: double-extension warning, risk 60, HIGH.

Recommended demonstration order:
Upload file 1 first to show a normal result. Then upload file 2 to show the
strongest error. Finally upload file 3 to explain double-extension attacks.

Important: File X-Ray is an educational triage tool, not antivirus software.
