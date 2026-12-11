# Simple Banking System

An educational Tkinter application that demonstrates account creation, demo login, deposits, withdrawals, balance lookup, and transaction history. The original project is credited to **Prashasy Ashok** in the [bundled instructions](SimpleBankingSystem_PYTHON/BankingSystemSimple/01%20READ%20ME%20FIRST%20%21%21%21%21.txt), which references code-projects.org. This version updates the existing demo with portable asset paths, numeric validation, verification of demo login details, and SQLite storage. Redistribution terms for the original code and artwork are unverified.

## Run locally

Use Python 3 with Tkinter and a graphical desktop. The standard library includes SQLite.

```sh
python SimpleBankingSystem_PYTHON/BankingSystemSimple/GUI-BankSystem.py
```

Create a fictional account or use the sample details in the bundled instructions. The first launch of an account operation imports the bundled records into a local database beside the script. Subsequent changes are written to the database, together with their transaction history. Move the database aside while the app is closed to restart with the bundled records.

For classroom demonstrations only. The original fixtures contain plaintext demo PINs, and the local database retains those credentials in plaintext. Use fictional records exclusively.
