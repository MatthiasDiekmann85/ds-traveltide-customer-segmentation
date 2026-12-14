# TravelTide Customer Segmentation

![Tests](https://github.com/MatthiasDiekmann85/traveltide-customer-segmentation/actions/workflows/tests.yml/badge.svg)

Dieses Portfolio-Projekt untersucht, wie sich aktive Kund:innen einer fiktiven E‑Booking-Plattform anhand ihres Nutzungs- und Buchungsverhaltens segmentieren lassen. Ziel ist eine datenbasierte Grundlage für ein Bonusprogramm: Die Analyse führt relationale Reise- und Sitzungsdaten zusammen, erstellt Merkmale auf Kundenebene, reduziert den Merkmalsraum mit PCA und bildet anschließend Segmente mit KMeans.

## Projektergebnisse

Notebook, Präsentation und Zusammenfassung gehören zusammen:

- [Finales Notebook](notebooks/traveltide_customer_segmentation.ipynb)
- [Präsentation](presentation/TravelTide_Rewards_Presentation.pdf)
- [Projektzusammenfassung](docs/Projektzusammenfassung_TravelTide.pdf)
- [PDF-README zum Bonusprogramm](docs/README_TravelTide_Bonusprogramm.pdf)

## Zentrale Ergebnisse

| Kennzahl | Gespeichertes Ergebnis |
| --- | ---: |
| Aktive Kund:innen | 5.998 |
| Sessions | 49.211 |
| Trips | 16.099 |
| PCA-Komponenten für mindestens 95 % Varianz | 15 |
| Bestes `k` nach Silhouette | **3** (`0,194`) |
| Für die Business-Analyse gewähltes `k` | **5** (`0,142`) |
| Kleinstes Cluster bei `k = 5` | 86 Personen (`1,4 %`) |

| Cluster | Anzahl | Anteil | Booking Share | Ø Trips | Ø Flugumsatz |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1.183 | 19,7 % | 0,08 | 1,05 | 325,95 USD |
| 1 | 451 | 7,5 % | 0,53 | 3,36 | 2.309,21 USD |
| 2 | 1.718 | 28,6 % | 0,53 | 4,36 | 1.684,03 USD |
| 3 | 2.560 | 42,7 % | 0,30 | 2,40 | 923,99 USD |
| 4 | 86 | 1,4 % | 0,36 | 2,13 | 11.251,28 USD |

Die statistische Modellselektion spricht für drei Cluster. Im Projekt wurde dennoch eine Fünf-Cluster-Lösung gewählt, um differenziertere Bonus- und Marketinghypothesen abzuleiten. Der fachliche Gewinn an Granularität geht mit geringerer Trennschärfe und einem sehr kleinen, ausgabenstarken Cluster einher. Die Segmentierung ist deshalb als explorative Entscheidungsgrundlage zu verstehen.

![Silhouette-Score für k = 3 bis 10](results/model_selection_silhouette.png)

## Bonusprogramm

Die passenden Phase‑7‑Exporte bestätigen für alle 5.998 Kund:innen dieselben Clusterzuordnungen wie der gespeicherte finale Notebook-Lauf. Auch die Perk-Zuordnung ist zeilenweise konsistent:

| Cluster | Vorgesehener Vorteil |
| ---: | --- |
| 0 | Kostenloses Aufgabegepäck |
| 1 | Exklusive Rabatte |
| 2 | Eine kostenlose Hotelnacht bei Flugbuchung |
| 3 | Keine Stornierungsgebühren |
| 4 | Kostenlose Hotelmahlzeit |

Die vollständigen Nutzer- und Perk-Exporte werden nicht veröffentlicht, weil für den Kursdatensatz keine Weitergabeerlaubnis besteht. Der [Konsistenzbericht](results/consistency_report.json) hält Quell-Hashes, Zeilenzahlen, Clustergrößen und alle ausgeführten Zuordnungsprüfungen maschinenlesbar fest.

## Methodik

1. Aktive Kohorte mit mehr als sieben Sessions seit dem 4. Januar 2023 per SQL bilden.
2. Sessions, Buchungen, Stornierungen, Rabatte sowie Flug- und Hotelmerkmale prüfen und bereinigen.
3. Verhaltens-, Reise- und Profilmerkmale auf Kundenebene aggregieren.
4. Fehlende Modellwerte mit `0` auffüllen und 26 Merkmale standardisieren.
5. Den Merkmalsraum per PCA auf 15 Komponenten reduzieren.
6. KMeans für `k = 3…10` mit `random_state=42` und `n_init=10` vergleichen.
7. Die statistisch beste Drei-Cluster-Lösung einer fachlich feineren Fünf-Cluster-Lösung gegenüberstellen.
8. Fünf kundenzentrierte Vorteile aus den gespeicherten Clusterprofilen ableiten.

Die Modellparameter stehen in [results/model_parameters.json](results/model_parameters.json), die Modellselektion in [results/model_selection.csv](results/model_selection.csv) und die aggregierten Clusterprofile in [results/cluster_summary.csv](results/cluster_summary.csv).

![Kumulative erklärte Varianz der PCA](results/pca_explained_variance.png)

## Datenquelle

TravelTide ist eine fiktive Lernfallstudie aus einem Masterschool-Mastery-Projekt. Die [öffentliche Programmbeschreibung](https://fs.masterschool.com/hubfs/Data%20SYLLABUS%20Feb2023.pdf) beschreibt Mastery-Projekte als praktische Portfolioarbeiten, stellt für diesen konkreten Datensatz jedoch keine öffentliche Downloadquelle oder Weitergabelizenz bereit.

Dieses Repository enthält daher keine Rohdaten, Datenbankzugänge oder zeilenweisen Nutzer-, Cluster- und Perk-Dateien. Das benötigte Schema, die geprüften Quellartefakte, ihre Hashes und Hinweise zur autorisierten Ausführung sind in [data/README.md](data/README.md) dokumentiert.

## Projektstruktur

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml
├── LICENSE
├── README.md
├── .python-version
├── pyproject.toml
├── uv.lock
├── notebooks/
│   └── traveltide_customer_segmentation.ipynb
├── data/
│   └── README.md
├── docs/
│   ├── Projektzusammenfassung_TravelTide.pdf
│   └── README_TravelTide_Bonusprogramm.pdf
├── presentation/
│   └── TravelTide_Rewards_Presentation.pdf
├── results/
│   ├── metrics.json
│   ├── model_parameters.json
│   ├── model_selection.csv
│   ├── cluster_summary.csv
│   ├── consistency_report.json
│   └── drei aggregierte Modellgrafiken
└── tests/
    └── test_repository_contract.py
```

## Installation und Ausführung

Die lokale Umgebung verwendet **Python 3.12.10**. Mit installiertem uv richten diese Befehle die Umgebung samt JupyterLab ein und öffnen die Notebook-Übersicht:

```bash
uv sync --locked
uv run --locked python -m ipykernel install --user --name ds_mastery_projekt --display-name "TravelTide (Python 3.12.10)"
uv run --locked jupyter lab
```

Für die Ausführung einer Arbeitskopie in JupyterLab den Kernel **TravelTide (Python 3.12.10)** wählen. Die Projektpakete sind in [pyproject.toml](pyproject.toml) deklariert, die vollständige Auflösung steht in [uv.lock](uv.lock).

| Einordnung | Versionen | Grundlage |
| --- | --- | --- |
| Belegt | Python 3.12 | Interpreterpfad und Wheel-Kennung in der gespeicherten Installationsausgabe |
| Belegt | Cartopy 0.25.0, GeoPandas 1.1.1, Matplotlib 3.10.0, NumPy 2.0.2, pandas 2.2.2, Shapely 2.1.2 | Installationsausgabe im finalen Notebook |
| Belegt | certifi 2025.11.12, contourpy 1.3.3, cycler 0.12.1, fonttools 4.60.1, kiwisolver 1.4.9, packaging 25.0, Pillow 11.3.0, pyogrio 0.11.1, pyparsing 3.2.5, pyproj 3.7.2, pyshp 3.0.2.post1, python-dateutil 2.9.0.post0, pytz 2025.2, six 1.17.0, tzdata 2025.2 | Indirekte Abhängigkeiten aus derselben Ausgabe |
| Näherung | Python 3.12.10 | Verfügbare Patchversion der belegten Python-Reihe |
| Näherung | branca 0.8.2, folium 0.20.0, python-dotenv 1.2.1, scikit-learn 1.6.1, seaborn 0.13.2, SQLAlchemy 2.0.44 | [Öffentliche Colab-Paketliste vom November 2025](https://github.com/googlecolab/backend-info/blob/13d109b4d620064091ad13c8257aafcf681f5bef/pip-freeze.txt) |
| Näherung | psycopg2-binary 2.9.11 | Zeitgenössische Version der im Notebook ungepinnt installierten 2.9-Reihe |
| Näherung | JupyterLab 4.3.4, ipykernel 6.29.5, nbclient 0.10.2 | Lokal verfügbare Werkzeugversionen für die Arbeit mit Notebook-Kopien |

Für einen autorisierten Datenbankzugriff erwartet die veröffentlichte Verbindungszelle folgende Umgebungsvariablen:

- `TT_DB_USER`
- `TT_DB_HOST`
- `TT_DB_NAME`
- `TT_DB_PASSWORD`
- optional `TT_DB_SSLMODE` mit dem Standard `require`

Das Notebook enthält die ursprünglichen Colab-spezifischen Installations- und Downloadzellen. Eine erneute Ausführung sollte deshalb nur nach Prüfung dieser Zellen, mit berechtigtem Datenzugriff und in einer bewusst festgeschriebenen Umgebung erfolgen.

Der öffentliche Repository-Vertrag benötigt nur die Python-Standardbibliothek:

```bash
uv run --locked python -B -m unittest discover -s tests -v
```

## Grenzen und nächste Schritte

- Die Kursdatenbank ist nicht öffentlich zugänglich. Die Ergebnisse sind deshalb als gespeicherte Notebook-Ausgaben und aggregierte Dateien in [results/](results/) dokumentiert und lassen sich von außen nicht neu berechnen.
- KMeans bevorzugt näherungsweise kompakte Cluster; Stabilität über Seeds, Resampling und alternative Verfahren ist nicht belegt.
- `k = 5` ist fachlich motiviert, nach Silhouette aber schwächer als `k = 3`.
- Cluster 4 umfasst nur 1,4 % der Kohorte und ist stark durch sehr hohe Flugpreise und Ausgaben geprägt.
- Vor einem Rollout sind Kostenmodell, Segmentstabilität, faire Behandlung demografischer Merkmale und kontrollierte A/B-Tests erforderlich.
