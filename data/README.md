# Datenhinweis

## Herkunft und Verfügbarkeit

Die Analyse verwendet die TravelTide-Lernfallstudie eines Masterschool-Mastery-Projekts. Die [öffentliche Programmbeschreibung](https://fs.masterschool.com/hubfs/Data%20SYLLABUS%20Feb2023.pdf) beschreibt Mastery-Projekte als praktische Portfolioarbeiten. Die Quelldaten lagen im Kurskontext in einer PostgreSQL-Datenbank mit den Tabellen `users`, `sessions`, `flights` und `hotels` vor. Für diesen konkreten Datensatz konnte keine öffentliche Downloadquelle oder Weitergabelizenz belegt werden.

Rohdaten, Datenbankzugänge und zeilenweise Nutzer-, Segment- oder Perk-Dateien sind deshalb nicht Teil dieses Repositorys. Berechtigte Kursteilnehmende müssen ihren eigenen Zugang über den jeweiligen Anbieter beziehen; dieses Repository stellt keinen Ersatzdownload bereit.

## Benötigtes Basisschema

- `users`: `user_id`, `birthdate`, `gender`, `married`, `has_children`, `home_country`, `home_city`, `home_airport`, `home_airport_lat`, `home_airport_lon`, `sign_up_date`
- `sessions`: `session_id`, `user_id`, `trip_id`, `session_start`, `session_end`, `page_clicks`, `flight_discount`, `flight_discount_amount`, `hotel_discount`, `hotel_discount_amount`, `flight_booked`, `hotel_booked`, `cancellation`
- `flights`: `trip_id`, `origin_airport`, `destination`, `destination_airport`, `seats`, `return_flight_booked`, `departure_time`, `return_time`, `checked_bags`, `trip_airline`, `destination_airport_lat`, `destination_airport_lon`, `base_fare_usd`
- `hotels`: `trip_id`, `hotel_name`, `nights`, `rooms`, `check_in_time`, `check_out_time`, `hotel_price_per_room_night_usd`

Die im Notebook erzeugte Session-Basis besitzt 41 Spalten. Die bereinigten Session- und Reiseexporte ergänzen `session_duration` als 42. Spalte. Die Nutzeraggregation besitzt 34 Spalten:

```text
user_id, birthdate, gender, married, has_children, sign_up_date,
home_country, home_city, home_airport, age, customer_age_months,
num_trips, num_flights, num_hotels, avg_flight_price, avg_hotel_nights,
avg_rooms, avg_checked_bags, total_flight_spend, favorite_airline,
favorite_destination, total_sessions, booking_sessions,
avg_session_duration, median_session_duration, avg_page_clicks,
median_page_clicks, flight_discount_rate, hotel_discount_rate,
cancellation_rate, flight_booking_rate, hotel_booking_rate,
booking_share, browsing_share
```

Die finalen zeilenweisen Ergebnisdateien besitzen folgende Schemata:

- `user_segments_Phase_7.csv`: `user_id`, `cluster`
- `user_perks_final_Phase_7.csv`: `user_id`, `cluster`, `recommended_perk`

## Datenkonsistenz des finalen Laufs

Die Exportkette des finalen Laufs ist durchgängig konsistent:

- 49.211 Sessionzeilen, 15.489 nicht stornierte Reisezeilen und 1.335 Zeilen mit auffälligen Hotelnächten
- 5.998 eindeutige Kund:innen in Nutzerbasis, Segment- und Perk-Export, mit identischen Nutzer- und Clusterzuordnungen
- Clustergrößen `1.183 / 451 / 1.718 / 2.560 / 86`, identisch zur Notebook-Ausgabe
- 45 aggregierte Profilwerte entsprechen den gespeicherten Clusterprofilen des Notebooks

Die Profilmittel des Notebooks verwenden `groupby(...).mean()` und ignorieren damit fehlende Werte. Für die PCA/KMeans-Modellmatrix werden fehlende Werte dagegen mit `0` imputiert. Diese beiden fachlich unterschiedlichen Schritte bildet der Repository-Vertrag getrennt nach.

Die vollständige Prüfkette mit Dateigrößen, Zeilen- und Spaltenzahlen sowie Prüfsummen steht maschinenlesbar im [Konsistenzbericht](../results/consistency_report.json).

## Referenzen im finalen Notebook

Die folgenden Zellnummern sind 0-basiert:

- `session_base.csv`: Zellen 60, 61, 62, 63, 65, 69 und 247
- `df_nights_problem.csv`: Zellen 103 und 247
- `df_session_clean.csv`: Zellen 117, 118 und 247
- `not_canceled_trips.csv`: Zellen 126, 128, 186 und 247
- `user_base.csv`: Zellen 181, 191, 192, 193, 195, 200 und 247
- `user_segments.csv`: Zellen 231, 232 und 247
- `user_perks_final.csv`: Zellen 240, 241 und 247

Die generischen Dateinamen im Notebook wurden nur aufgrund dieser vollständigen Zell-, Nutzer-, Hash- und Ergebniszuordnung den Phase‑7‑Artefakten zugeordnet.

## Ausführung mit berechtigtem Zugriff

1. `TT_DB_USER`, `TT_DB_HOST`, `TT_DB_NAME` und `TT_DB_PASSWORD` sicher als Umgebungsvariablen setzen.
2. Optional `TT_DB_SSLMODE` setzen; Standard ist `require`.
3. Colab-spezifische Installations- und Downloadzellen vor der Ausführung prüfen.
4. Das Notebook nur in einer bewusst festgeschriebenen Umgebung von oben nach unten ausführen.
5. Neu erzeugte Nutzer-, Session-, Cluster- oder Prediction-Zeilen nicht committen.
6. Aggregierte Kennzahlen erneut gegen Clustergrößen, Profile und Perk-Mapping prüfen.
