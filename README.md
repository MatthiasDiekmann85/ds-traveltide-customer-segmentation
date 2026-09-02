# TravelTide Customer Segmentation

![Tests](https://github.com/MatthiasDiekmann85/traveltide-customer-segmentation/actions/workflows/tests.yml/badge.svg)

Dieses Portfolio-Projekt untersucht, wie sich aktive Kund:innen einer fiktiven E‑Booking-Plattform anhand ihres Nutzungs- und Buchungsverhaltens segmentieren lassen. Ziel ist eine datenbasierte Grundlage für ein Bonusprogramm: Die Analyse führt relationale Reise- und Sitzungsdaten zusammen, erstellt Merkmale auf Kundenebene, reduziert den Merkmalsraum mit PCA und bildet anschließend Segmente mit KMeans.

## Finale Abgabeartefakte

Die bewerteten Projektbestandteile bleiben als zusammengehöriges Paket erhalten:

- [Finales Notebook](notebooks/traveltide_customer_segmentation.ipynb)
- [Präsentation](presentation/TravelTide_Rewards_Presentation.pdf)
- [Projektzusammenfassung](docs/Projektzusammenfassung_TravelTide.pdf)
- [PDF-README zum Bonusprogramm](docs/README_TravelTide_Bonusprogramm.pdf)

Die drei PDFs wurden byteidentisch aus dem finalen Projektordner übernommen. Im Notebook wurde ausschließlich die eingebettete Datenbankkonfiguration sicher ersetzt; Details stehen unter [Veröffentlichungshinweis](#veröffentlichungshinweis).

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

Die vollständigen Nutzer- und Perk-Exporte werden wegen der nicht belegten öffentlichen Weitergabelizenz nicht veröffentlicht. Der [Konsistenzbericht](results/consistency_report.json) hält Quell-Hashes, Zeilenzahlen, Clustergrößen und alle ausgeführten Zuordnungsprüfungen maschinenlesbar fest.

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
├── requirements.txt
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

Empfohlen ist Python 3.11 oder 3.12. Der gespeicherte Lauf dokumentiert exakte Versionen für pandas, NumPy, Matplotlib, GeoPandas, Shapely und Cartopy; diese stehen fest in [requirements.txt](requirements.txt). Für weitere verwendete Pakete sind kompatible Versionsbereiche angegeben, weil kein vollständiger Environment-Lock des Abgabelaufs vorliegt.

```bash
python -m venv .venv
python -m pip install -r requirements.txt
jupyter lab notebooks/traveltide_customer_segmentation.ipynb
```

Unter Windows wird die Umgebung mit `.venv\Scripts\Activate.ps1`, unter Linux und macOS mit `source .venv/bin/activate` aktiviert.

Für einen autorisierten Datenbankzugriff erwartet die veröffentlichte Verbindungszelle folgende Umgebungsvariablen:

- `TT_DB_USER`
- `TT_DB_HOST`
- `TT_DB_NAME`
- `TT_DB_PASSWORD`
- optional `TT_DB_SSLMODE` mit dem Standard `require`

Das Notebook enthält die ursprünglichen Colab-spezifischen Installations- und Downloadzellen. Eine erneute Ausführung sollte deshalb nur nach Prüfung dieser Zellen, mit berechtigtem Datenzugriff und in einer bewusst festgeschriebenen Umgebung erfolgen. Für die Portfolio-Aufbereitung wurde das Notebook nicht neu ausgeführt.

Der öffentliche Repository-Vertrag benötigt nur die Python-Standardbibliothek:

```bash
python -m unittest discover -s tests -v
```

## Veröffentlichungshinweis

Das öffentliche Notebook bewahrt alle 248 Zellen, die Ausführungszähler der 110 Codezellen und sämtliche fachlichen Ausgaben des bewerteten Finalstands. Dazu gehören Beispielkund:innen der Aufgabenstellung, Tabellen- und Datenbeispiele, Personas, Briefing-Bilder, Scatterplots, Heatmap, Karte, Warn- und Laufzeitausgaben sowie Colab-Downloads.

Geändert wurde nur Zelle 17: Das eingebettete Datenbank-Credential und interne Verbindungswerte wurden durch Umgebungsvariablen und `SQLAlchemy.URL.create` ersetzt. Der Ausführungszähler und die unkritische gespeicherte Verbindungsausgabe blieben erhalten. Keine Ausgabe wurde geleert; alle anderen Zellen sind in Quelle, Metadaten und Outputs identisch zum bewerteten Notebook. Die Prüfhashes stehen in [results/metrics.json](results/metrics.json).

## Grenzen und nächste Schritte

- Der gespeicherte Lauf wurde mangels vollständigem Environment-Lock und öffentlichem Datenzugang nicht reproduziert.
- KMeans bevorzugt näherungsweise kompakte Cluster; Stabilität über Seeds, Resampling und alternative Verfahren ist nicht belegt.
- `k = 5` ist fachlich motiviert, nach Silhouette aber schwächer als `k = 3`.
- Cluster 4 umfasst nur 1,4 % der Kohorte und ist stark durch sehr hohe Flugpreise und Ausgaben geprägt.
- Die finalen Phase‑7‑Exporte sind konsistent; gleichnamige Dateien im Ergebnisordner des Projektarchivs stammen nachweislich aus einem anderen Lauf und wurden nicht verwendet.
- Vor einem Rollout sind Kostenmodell, Segmentstabilität, faire Behandlung demografischer Merkmale und kontrollierte A/B-Tests erforderlich.
