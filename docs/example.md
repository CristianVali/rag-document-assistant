# Exemplu: runbook incident baza de date

Când aplicația răspunde lent, verifică mai întâi sesiunile blocate din baza de date.
Dacă tablespace-ul USERS depășește 90% ocupare, extinde fișierul de date sau arhivează date vechi.
Pentru erori de conexiune, verifică listener-ul și numărul maxim de procese configurat.
După orice modificare, rulează un health-check și notează acțiunile în ticket.
