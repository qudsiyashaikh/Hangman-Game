<img width="642" height="452" alt="Screenshot 2026-11-27 150244" src="https://github.com/user-attachments/assets/a540aca3-45a5-41f3-8c4b-e7d8e6136679" />


# 🎯 Hangman Game 

A browser-based **Hangman** word-guessing game built with **Django** as part of my **60-Day Unique Python Projects Challenge**. Players guess one letter at a time to reveal the hidden word before running out of lives.

## 🛠️ Tech Stack Used
* **Python** (Word Selection, Guess Tracking & Win/Loss Logic)
* **Django** (Web Framework, POST Request Handling & Template Rendering)
* **HTML5 & CSS3** (Game Card Interface)

## 🎯 Features
* Random word selection and live masked display (`_ _ _ _`).
* Tracks remaining lives, duplicate letter guesses, and wrong letter history.
* Instant win/loss detection with one-click replay.
* CSRF-protected POST requests tested locally on Brave Browser.

## ▶️ How to Run Locally
```bash
python app.py
