# UKBIC De-Gas Simulation Platform (Django)

This repository contains a Django project plus a physics-based **De-Gas Simulation** frontend.

## Prerequisites

- Python 3.10+
- pip

## Setup & run (Django dev server)

1. Create a virtual environment:
   ```bash
   python3 -m venv .venv
   ```
2. Activate it:
   ```bash
   source .venv/bin/activate
   ```
3. Install dependencies (Django):
   ```bash
   pip install django
   ```
   > If you already have a `requirements.txt` in your environment, install from that instead.
4. Start the server (choose any port):
   ```bash
   python manage.py runserver 8000
   ```
   (Example: use a different port like `8002` if that’s what you started.)

## Open the simulation page

At the moment, the simulation UI is implemented as a standalone HTML file:

- `ukbic_degas_sim5.html`

Because Django routing for this page is not implemented yet in this repo, the current workflow is:

### Option A (recommended for now): open the HTML directly

Open:

- `ukbic_degas_sim5.html`

in your browser.

### Option B: serve via Django (recommended)

This repo now exposes the simulation page at:

- http://127.0.0.1:8000/sim/

(Uses Django to read and return `ukbic_degas_sim5.html`.)

## Test the simulation (tester instructions)

1. Log in using the test credentials embedded in the page’s JavaScript.

   - Username: `admin`  
     Password: `admin`
   - Username: `helen`  
     Password: `walker`
   - Username: `andrew`  
     Password: `robinson`

2. Navigate to **De-Gas Simulation**.
3. Enter parameters (Vessel Size, Mix Volume, Slurry Density, Viscosity, Degas Pressure, Initial Bubble Radius, Surface Tension).
4. Click **Run Simulation**.

### Expected results

- The results area should populate with:
  - Final bubble radius
  - De-gas time
  - Calc time
- Two charts should render:
  - Bubble radius vs time
  - Bubble height vs time
- No obvious JavaScript errors in the browser console.

## Subscription / payment → access level wording

The backend models in `core/migrations` define a `UserProfile.plan` tier concept:

- `standard`
- `professional`
- `enterprise`

In this repo version, the simulation page UI is gated by embedded credentials in the HTML/JS. The wording on the simulation page explains how subscription tiers are intended to map to simulation availability.
