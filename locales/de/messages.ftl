### --- ЗАГАЛЬНІ ТА ГОЛОВНЕ МЕНЮ ---
start-hello = Hallo! Bitte wählen Sie Ihre Sprache.
lang-selected = ✅ Super! Deutsch ausgewählt. Jetzt können Sie die Menü-Tasten unten nutzen, um Ihre Grüße zu verwalten 👇

# Кнопки головного меню
check = 🟰 Überprüfen
delete = ➖ Löschen
create = ➕ Erstellen
btn-back = ⬅️ Zurück
btn-cancel = ❌ Abbrechen
cancelled = ❌ Aktion abgebrochen.
err-use-buttons = ⚠️ Bitte benutzen Sie die Menüschaltflächen und geben Sie keinen Text manuell ein.

### --- КРОК 1: ВИБІР ЧАТУ ---
step-1-choose = Schritt 1. Wählen Sie einen Chat aus der Liste unten:
btn-choose-group = 📂 Gruppe auswählen
default-group-name = Ausgewählte Gruppe
no-chats-found = ⚠️ Ich konnte keine Chats finden. Fügen Sie mich zuerst zu einer Gruppe hinzu!
err-bot-not-in-chat = ❌ Ich bin kein Mitglied dieser Gruppe. Bitte fügen Sie mich hinzu.
err-bot-no-access = ❌ Ich habe keinen Zugriff auf diesen Chat.

### --- КРОК 2: ВИБІР КОРИСТУВАЧА ---
step-2-choose-user = Schritt 2. Wählen Sie eine Person aus:
btn-choose-user = 👤 Benutzer wählen
placeholder-select-user = Wählen Sie einen Benutzer oder geben Sie einen Namen ein...
no-users-found = ⚠️ Ich sehe noch keine Benutzer.
err-user-selection = Fehler bei der Benutzerauswahl.

### --- КРОК 3-5: ПАРАМЕТРИ ТЕКСТУ ---
step-3-reason = Schritt 3. Was ist der Anlass? (z.B. Geburtstag)

step-4-style = Schritt 4. Wählen Sie den Stil:
step-4-custom-prompt = ✍️ Bitte schreiben Sie, welchen Stil Sie wünschen:
btn-funny = 😎 Lustig
btn-formal = 👔 Formell
btn-heartfelt = 🤗 Herzlich
btn-custom = ✨ Eigener

step-5-template = Schritt 5. Wählen Sie den Hintergrund:
btn-balloons = 🎈 Ballons
btn-cake = 🎂 Kuchen
btn-space = 🚀 Weltraum
btn-neutral = 🌌 Neutral

### --- КРОК 6: ФОТО ---
step-6-photo = Schritt 6. Senden Sie ein Foto der Person 📸 Oder schreiben Sie 'nein' zum Überspringen.
feedback-photo-saved = ✅ Foto gespeichert.
feedback-photo-skipped = 👌 Foto übersprungen.
err-photo = ⚠️ Ich erwarte entweder ein Foto oder das Wort 'nein'.

### --- КРОК 7-8: ДАТА ТА ЧАС ---
step-7-date = Schritt 7. Wählen Sie ein Datum aus dem Kalender:
err-date-past = ⛔️ Sie können kein Datum in der Vergangenheit wählen!
err-date-future = ⛔️ Die Planung ist auf 1 Jahr begrenzt.

step-8-time = ✅ Datum ausgewählt. Wählen Sie nun die Uhrzeit:
btn-choose-time =  Zeit wählen

### --- КРОК 9: ДОДАТКОВІ ПОБАЖАННЯ ---
step-9-description = ✍️ Haben Sie spezielle Wünsche für die KI? Schreiben Sie unten oder senden Sie «-» zum Überspringen.
feedback-desc-skipped = 👌 Keine zusätzlichen Wünsche hinzugefügt.
feedback-desc-saved = 📝 Wünsche gespeichert.
err-text-only = ⚠️ Bitte senden Sie eine Textnachricht oder «-».

### --- ПІДСУМОК (SUMMARY) ---
summary-caption = ✅ Überprüfen Sie die Daten:
summary-chat = 💬 Chat
summary-user = 👤 Benutzer
summary-reason = 🎉 Anlass
summary-style = 🎨 Stil
summary-template = 🖼 Vorlage
summary-photo = 📸 Foto
summary-date = 📅 Datum
summary-time = ⏰ Zeit
summary-wishes = 📝 Wünsche
summary-confirm = Ist alles korrekt?

btn-confirm = ✅ Ja, einreihen
final_ok = ✅ Super! Begrüßungen sind in der Warteschlange.
final_not_ok = ❌ Abgebrochen. Geben Sie /create ein, um von vorn zu beginnen.

### --- ГЕНЕРАЦІЯ AI ---
wait-ai-generating = ⏳ KI generiert den Glückwunsch... Das dauert ein paar Sekunden.
wait-ai-regenerating = 🔄 Schreibe neu...

ai-result-header = ✨ Hier ist das Ergebnis: Was machen wir als nächstes?

    { $text }
ai-new-result = ✨ Neuer Entwurf:
    { $text }

btn-approve = ✅ Absenden
btn-regenerate = 🔄 Neu generieren
confirm-back-label = Zurückgekehrt. Ist alles korrekt?

### --- УПРАВЛІННЯ ЗАВДАННЯМИ (CHECK/DELETE) ---
no_planned = Sie haben keine geplanten Grüße.
list_header = Ihre geplanten Grüße:
date_label = Datum
reason_label = Grund
task_id = Aufgaben-ID:

no_active_del = Sie haben keine aktiven Aufgaben zum Löschen 🤷‍♂️
click_del = Klicken Sie auf eine Aufgabe, um sie zu löschen:
deleted_ok = ✅ Aufgabe gelöscht!
del_error = Fehler beim Löschen.

### --- ПОВІДОМЛЕННЯ ТА НОТИФІКАЦІЇ ---
notify-bot-kicked = ⚠️ Der Bot wurde aus der Gruppe "{ $chat_title }" entfernt.
    Alle geplanten Aufgaben wurden ins Archiv verschoben.
    ⏳ Wichtig: Wenn der Bot nicht innerhalb von 10 Tagen wieder hinzugefügt wird, werden diese Aufgaben endgültig gelöscht. 
    
success-created = ✅ Glückwunsch erfolgreich erstellt und в die Warteschlange eingereiht!
archive_header = ⚠️ Archiviert (Bot entfernt):
archive_note = (Wird in 10 Tagen gelöscht)

notify-tasks-restored = ✅ Der Bot ist in die Gruppe "{ $chat_title }" zurückgekehrt!
    ♻️ Ihre Aufgaben ({ $count }) wurden erfolgreich aus dem Archiv wiederhergestellt.

bot-welcome-group = Hallo zusammen! Ich bin wieder da und bereit zu arbeiten. 🫡