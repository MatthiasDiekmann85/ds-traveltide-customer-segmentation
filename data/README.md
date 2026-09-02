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

## Geprüfte Datenprovenienz

Alle Pfade in dieser Tabelle sind relativ zum eindeutig zugeordneten Ordner `Data_Science_Mastery_Projekt` innerhalb des angegebenen Term‑07‑Archivs. Die Dateien wurden ausschließlich read-only geprüft und werden nicht veröffentlicht.

| Quellartefakt | Bytes | Datenzeilen | Spalten | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `Woche_01_EDA_und_Kohortenauswahl/session_base_Phase_7.csv` | 13.536.709 | 49.211 | 41 | `80f45e1520712b151df048cf73f260d0c4761a82420a15eeff89385ae040dd18` |
| `Woche_01_EDA_und_Kohortenauswahl/df_session_clean_Phase_7.csv` | 13.810.693 | 49.211 | 42 | `b4e8c5cf3e98ff96030863333c7e77981a8d557cd74f5c2d1f8ad274ed2bdf65` |
| `Woche_01_EDA_und_Kohortenauswahl/not_canceled_trips_Phase_7.csv` | 6.197.764 | 15.489 | 42 | `f4ca39229a6b95f8c9a23b83daa731a2d10f01af411721cf7f45db6cf52b691e` |
| `Woche_01_EDA_und_Kohortenauswahl/df_nights_problem_Phase_7.csv` | 164.240 | 1.335 | 7 | `c0a4d75a12bb95904c3ac47041157af3af8b82794c323bcce1702210dfb46fa1` |
| `Woche_02_Feature_Engineering_und_Metriken/user_base_Phase_7.csv` | 1.277.088 | 5.998 | 34 | `08e506f95366e7db138ed67737698d6c0f9cf250d6830e6cfb1cf18993b2afc2` |
| `Woche_03_Kundensegmentierung/user_segments_Phase_7.csv` | 53.996 | 5.998 | 2 | `c73fd526ead8f6ca3121b3ba1f9930dfbd0ccccfe9405baee6c069822983c8a8` |
| `Woche_03_Kundensegmentierung/user_perks_final_Phase_7.csv` | 191.538 | 5.998 | 3 | `0fe3d7947c373199f52b24f388e7843c6d8de31eb56419793814c25964391a3c` |

Diese sieben Phase‑7‑Dateien bilden die vollständige Zwischen- und Ergebnisexportkette des finalen gespeicherten Laufs:

- 49.211 Sessionzeilen, 15.489 nicht stornierte Reisezeilen und 1.335 Zeilen mit auffälligen Hotelnächten;
- 5.998 eindeutige Nutzer:innen in Nutzerbasis, Segment- und Perk-Export;
- identische Nutzer- und Clusterzuordnungen in Segment- und Perk-Export;
- Clustergrößen `1.183 / 451 / 1.718 / 2.560 / 86`, identisch zur Notebook-Ausgabe;
- keine Abweichung von der fünfstufigen Perk-Zuordnung;
- 45 geprüfte aggregierte Profilwerte entsprechen den gespeicherten Clusterprofilen des Notebooks.

Die Profilmittel des Notebooks verwenden die Pandas-Semantik `groupby(...).mean()` und ignorieren fehlende Werte. Für die PCA/KMeans-Modellmatrix werden fehlende Werte dagegen separat mit `0` imputiert. Der Repository-Vertrag bildet diese beiden fachlich unterschiedlichen Schritte ausdrücklich nach.

Gleichnamige Dateien unter `Projekt/TravelTide/01_Datenbasis` und `Projekt/TravelTide/02_Ergebnisse` sind ältere Projektkopien und unterscheiden sich von den Phase‑7‑Dateien. Insbesondere ihre Clusterzuordnungen weichen vom finalen Notebook und den Phase‑7‑Exporten ab. Sie wurden nicht für die öffentlichen Ergebnisse verwendet. Der [Konsistenzbericht](../results/consistency_report.json) dokumentiert die maßgebliche Phase‑7‑Kette maschinenlesbar.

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
