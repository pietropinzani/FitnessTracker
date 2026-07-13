# Fitness Tracker

Applicazione per il monitoraggio degli allenamenti — Full-Stack Web Application sviluppata con Django 4.2.
Progetto d'esame per il corso di Progettazione e Produzione Multimediale (Back-end PPM 2026) di **Pietro Pinzani** (A.A. 2025/2026).

**Sito online:** https://fitnesstracker-u1p9.onrender.com

---

Fitness Tracker permette di registrare i propri allenamenti, fissare obiettivi di fitness e monitorare i progressi di peso nel tempo. L'accesso è regolato da due ruoli: l'**Utente standard** gestisce i propri dati, mentre il **Coach** segue gli atleti assegnati e lascia feedback sui loro allenamenti.

| Capacità | Utente | Coach |
|---|:---:|:---:|
| Registrarsi, accedere e modificare il proprio profilo | Sì | Sì |
| Dashboard personale con statistiche rapide | Sì | — |
| CRUD completo sui propri allenamenti | Sì | — |
| Creare/modificare obiettivi e segnarli come raggiunti o abbandonati | Sì | — |
| Registrare voci di progresso e vederle su un grafico | Sì | — |
| Cercare un coach e inviare una richiesta di coaching | Sì | — |
| Vedere gli atleti assegnati e il loro profilo completo | — | Sì |
| Creare, modificare ed eliminare obiettivi per i propri atleti | — | Sì |
| Lasciare feedback sugli allenamenti degli atleti | — | Sì |
| Gestire le richieste ricevute (accettare o rifiutare) | — | Sì |

Il coach vede gli allenamenti dei propri atleti in sola lettura e può soltanto aggiungervi un feedback. Un utente ha un solo coach alla volta: l'assegnazione passa da un flusso di richieste (l'utente invia, il coach accetta o rifiuta dalla casella "Requests"). I permessi sono imposti nelle view, non solo nascosti nell'interfaccia.

Alcuni dettagli dei contenuti gestiti:

- **Allenamento** — tipo, data, durata, calorie e note.
- **Obiettivo** — stato attivo / raggiunto / abbandonato, con azioni rapide per cambiarlo.
- **Progresso** — peso e massa grassa su un grafico a linee (Chart.js).
- **Dashboard utente** — giorni consecutivi di allenamento e calorie della settimana, oltre alle statistiche di base.
- **Profilo** — immagine personale o, in mancanza, avatar con l'iniziale colorata.

I dati inseriti vengono validati. Le principali validazioni:

- durata allenamento maggiore di zero e non oltre 600 minuti; calorie mai negative;
- titolo obiettivo di almeno 3 caratteri;
- peso tra 0 e 400 kg, massa grassa (se indicata) tra 0 e 75%;
- feedback del coach di almeno 3 caratteri;
- registrazione con le validazioni standard di Django (password robusta, password coincidenti, username univoco) più il controllo di email non già registrata;
- campi obbligatori vuoti segnalati con errore in stile Django.

Il database SQLite (`db.sqlite3`) è incluso e già pre-popolato con dati realistici (28 allenamenti, 6 obiettivi, 19 voci di progresso, feedback e richieste di coaching) e con i seguenti account demo:

| Username | Password | Ruolo |
|---|---|---|
| admin_demo | admin12345 | Amministratore (superuser) |
| coach_demo | coach12345 | Coach |
| coach2_demo … coach5_demo | coach12345 | Coach |
| user_demo | user12345 | Utente standard |
| user2_demo | user12345 | Utente standard |
| user3_demo | user12345 | Utente standard (senza coach) |

`user_demo` e `user2_demo` sono seguiti da `coach_demo`. `user3_demo` non ha ancora un coach e ha una richiesta in sospeso verso `coach2_demo` e una rifiutata da `coach_demo`. L'account superuser `admin_demo` accede al pannello di amministrazione di Django (`/admin/`) dalla voce **Admin** nella barra di navigazione.

Per eseguire il progetto in locale si clona il repository, si crea e attiva un virtual environment, si installano le dipendenze e si avvia il server. Il database è già incluso, quindi la migrazione serve solo se si vuole ricostruirlo da zero.

```bash
git clone https://github.com/pietropinzani/FitnessTracker.git
cd FitnessTracker
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Per ricreare il database da zero, dopo le migrazioni si usa il comando di popolamento incluso:

```bash
python manage.py migrate
python manage.py seed_demo_data
```

## Test dal browser

Il comportamento dei permessi si può verificare dal browser così:

1. Accedere come `user_demo`: creare un allenamento (Workouts → Log a workout), poi modificarlo, aggiungere un obiettivo e una voce di progresso, verificando che il grafico del peso si aggiorni.
2. Fare logout e accedere come `coach_demo`: da "My Athletes" aprire un allenamento di `user_demo` e lasciare un feedback.
3. Tornare come `user_demo`: il feedback del coach è ora visibile sull'allenamento.
4. Sempre come `user_demo`, provare a modificare direttamente un obiettivo di un altro utente cambiando l'id nell'indirizzo (cambia `/goals/<id>/edit/` con l'id di un obiettivo di `user2_demo`, ad esempio `/goals/5/edit/`): compare il messaggio "You do not have permission to perform this action." e si viene reindirizzati alla dashboard.
5. Accedere come `user3_demo` (senza coach) e andare su **Find a Coach**: è già presente una richiesta in sospeso verso `coach2_demo` (dai dati demo) — annullarla con **Cancel request**.
6. Cercare "yoga" nel campo di ricerca, trovare `coach3_demo` e inviargli una nuova richiesta.
7. Fare logout e accedere come `coach3_demo`: da **Requests** accettare la richiesta di `user3_demo`, che compare così tra gli atleti in **My Athletes**.
8. Da lì aprire il profilo completo di `user3_demo` (workout, grafico progressi) e usare **Add goal** per assegnargli un obiettivo, verificando che compaia nel suo profilo.

## Tecnologie

- Python / Django 4.2
- SQLite (`db.sqlite3`, incluso e pre-popolato)
- Bootstrap 5 + Material Icons
- Chart.js (grafici dei progressi)
- Gunicorn + WhiteNoise (esecuzione e file statici in produzione)

## Struttura del progetto

```
FitnessTracker/
    accounts/         utenti, autenticazione, profili e coaching
    workouts/         allenamenti, obiettivi, progressi e feedback
    templates/        template base condiviso
    static/           CSS
    db.sqlite3        database SQLite pre-popolato
    requirements.txt  dipendenze Python
    Procfile          comando di avvio per il deploy
    manage.py         strumento di gestione di Django
```
