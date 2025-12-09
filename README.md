# 💡 RPi PWM Light Controller (Web Brightness Control)

This is a Flask web application for controlling the brightness of an LED connected to a Raspberry Pi via **PWM (Pulse Width Modulation)**.

---

## Features

* **Web Control:** Adjust brightness 0-100% via a web slider.
* **Persistent State:** Saves the last brightness level to `brightness_state.json` and restores it on startup.
* **Robust:** Ensures **GPIO cleanup** using `atexit`.
* **Testing:** Includes a **Mock Controller** for development outside of the RPi environment.

---

## Tech Stack

* **Backend:** Python (Flask, RPi.GPIO)
* **Frontend:** HTML/CSS/JS

---

## Setup

1.  **Prerequisites:** Raspberry Pi, LED circuit, Python 3.
2.  **Dependencies:** `pip install Flask RPi.GPIO`.
3.  **Run:** `python pi_server.py`.

Access the interface at `http://<your_pi_ip>:<port>`.

---