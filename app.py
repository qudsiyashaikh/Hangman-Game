import random
import sys
from django.conf import settings
from django.core.management import execute_from_command_line
from django.http import HttpResponse
from django.template import Context, Template
from django.urls import path

settings.configure(
    DEBUG=True,
    ROOT_URLCONF=__name__,
    SECRET_KEY="super-secret-key-for-hangman-game",
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
        }
    ],
)

WORDS = [
    "python",
    "django",
    "server",
    "browser",
    "database",
    "terminal",
    "function",
    "variable",
]

MAX_LIVES = 6


def build_display(word, guessed):
    return " ".join(ch.upper() if ch in guessed else "_" for ch in word)


def hangman_view(request):
    if request.method == "POST":
        action = request.POST.get("action", "guess")
        word = request.POST.get("word", "").lower()
        guessed_raw = request.POST.get("guessed", "")
        lives_raw = request.POST.get("lives", str(MAX_LIVES))

        if action == "new" or word not in WORDS:
            word = random.choice(WORDS)
            guessed = []
            lives = MAX_LIVES
            status_msg = "New game started! Guess one letter."
            status_type = "info"
        else:
            guessed = [c for c in guessed_raw.split(",") if c in "abcdefghijklmnopqrstuvwxyz"]
            try:
                lives = int(lives_raw)
            except ValueError:
                lives = MAX_LIVES

            letter = request.POST.get("letter", "").strip().lower()
            if not letter or len(letter) != 1 or letter not in "abcdefghijklmnopqrstuvwxyz":
                status_msg = "Please enter a single English letter (A-Z)."
                status_type = "warn"
            elif letter in guessed:
                status_msg = f"You already guessed '{letter.upper()}'. Try another letter."
                status_type = "warn"
            else:
                guessed.append(letter)
                if letter in word:
                    status_msg = f"Good guess! '{letter.upper()}' is in the word."
                    status_type = "win"
                else:
                    lives -= 1
                    status_msg = f"Wrong guess! '{letter.upper()}' is not in the word."
                    status_type = "lose"
    else:
        word = random.choice(WORDS)
        guessed = []
        lives = MAX_LIVES
        status_msg = "Guess one letter to start!"
        status_type = "info"

    display_word = build_display(word, guessed)
    wrong_letters = [c.upper() for c in guessed if c not in word]
    won = all(ch in guessed for ch in word)
    lost = lives <= 0 and not won
    game_over = won or lost

    if won:
        status_msg = f"You win! The word was {word.upper()}."
        status_type = "win"
    elif lost:
        status_msg = f"Game over! The word was {word.upper()}."
        status_type = "lose"

    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Hangman Game - Django</title>
        <style>
            body { font-family: Arial, sans-serif; background: #111827; color: #f9fafb; text-align: center; margin-top: 55px; }
            .card { display: inline-block; background: #1f2937; padding: 34px; border-radius: 14px; width: 440px; box-shadow: 0 8px 24px rgba(0,0,0,0.45); border: 1px solid #374151; }
            h2 { color: #fbbf24; margin-top: 0; }
            .lives { font-size: 16px; margin: 10px 0; color: #fca5a5; font-weight: bold; }
            .word { font-family: monospace; font-size: 32px; letter-spacing: 6px; margin: 22px 0; color: #6ee7b7; }
            input[type="text"] { width: 70px; padding: 10px; font-size: 22px; text-align: center; text-transform: uppercase; border-radius: 8px; border: 1px solid #4b5563; background: #111827; color: #fff; }
            button { padding: 11px 20px; font-size: 16px; font-weight: bold; border: none; border-radius: 8px; cursor: pointer; margin-left: 8px; }
            .btn-guess { background: #10b981; color: #062e16; }
            .btn-guess:hover { background: #34d399; }
            .btn-new { background: #3b82f6; color: #fff; margin-top: 12px; }
            .btn-new:hover { background: #60a5fa; }
            .wrong { margin-top: 16px; font-size: 14px; color: #d1d5db; }
            .msg { margin-top: 18px; padding: 12px; border-radius: 8px; font-weight: bold; font-size: 15px; }
            .info { background: rgba(59, 130, 246, 0.2); color: #93c5fd; }
            .win { background: rgba(16, 185, 129, 0.25); color: #6ee7b7; }
            .lose { background: rgba(239, 68, 68, 0.25); color: #fca5a5; }
            .warn { background: rgba(245, 158, 11, 0.25); color: #fcd34d; }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>🎯Hangman Game </h2>
            <div class="lives">Lives Left: {{ lives }} / {{ max_lives }}</div>
            <div class="word">{{ display_word }}</div>

            <form method="POST">
                {% csrf_token %}
                <input type="hidden" name="word" value="{{ word }}">
                <input type="hidden" name="guessed" value="{{ guessed_str }}">
                <input type="hidden" name="lives" value="{{ lives }}">

                {% if not game_over %}
                    <input type="text" name="letter" maxlength="1" autofocus required>
                    <button type="submit" name="action" value="guess" class="btn-guess">Guess</button>
                {% else %}
                    <button type="submit" name="action" value="new" class="btn-new">Play Again</button>
                {% endif %}
            </form>

            <div class="wrong">
                Wrong letters: {% if wrong_letters %}{{ wrong_letters|join:", " }}{% else %}None{% endif %}
            </div>

            <div class="msg {{ status_type }}">{{ status_msg }}</div>
        </div>
    </body>
    </html>
    """
    t = Template(html_content)
    c = Context({
        "word": word,
        "guessed_str": ",".join(guessed),
        "lives": lives,
        "max_lives": MAX_LIVES,
        "display_word": display_word,
        "wrong_letters": wrong_letters,
        "game_over": game_over,
        "status_msg": status_msg,
        "status_type": status_type,
        "request": request,
    })
    return HttpResponse(t.render(c))


urlpatterns = [
    path("", hangman_view),
]

if __name__ == "__main__":
    execute_from_command_line([sys.argv[0], "runserver"])