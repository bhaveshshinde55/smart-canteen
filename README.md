# Smart Canteen 360 — Nutan College Canteen System

A full-stack smart canteen management and food ordering system built with **Python**, **Flask**, **SQLite**, and **Kivy**.

## Features
- **Owner Web Dashboard (`app.py`):**
  - Owner login (`owner` / `owner123` by default)
  - Live crowd & service-time controls with automatic wait-time estimation
  - Real-time order tracking and status updates (`Pending` → `Accepted` → `Preparing` → `Ready` → `Completed`)
  - Food menu management (add, enable/disable, or delete items)
- **Student Mobile App (`main.py`):**
  - Real-time crowd status & estimated wait time synced from the server
  - Interactive menu browsing, cart management, and live order tracking
  - Automated Android `.apk` builds via GitHub Actions

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Owner Web Dashboard & API
```bash
python app.py
```
Open `http://127.0.0.1:5000` in your browser and log in with `owner` / `owner123`.

### 3. Run the Student App
Open a second terminal and run:
```bash
python main.py
```
