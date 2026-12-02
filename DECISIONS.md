2026-12-02 13:20 | Problem design | site or tool? | local command-line module, no web deploy | spec: run on own PC
2026-12-02 13:20 | Data | no JSON, page may change | fetch and parse live HTML every run, no cache | spec requires it
2026-12-02 13:20 | How to run it | language | Python 3 (requests + BeautifulSoup) | known to team, good HTML parsing
2026-12-02 13:25 | Problem design | graduate (YL/PhD) sections | keep in data, rank low, never drop | rarely taken
2026-12-02 13:25 | Objective | one failed lower-year course | always placed (hard constraint) | avoid falling behind
2026-12-02 13:25 | AI use | member B agent setup | orchestrator Opus 5.5 high + 3 Opus 5.5 medium | bounded tasks
2026-12-02 13:26 | Other topics | who does what | A = M79: code, agent rules; B = M40: docs, tests, validator | split
2026-12-02 13:34 | AI use | brief hides a note to AI agents | accepted: agents give options, members decide | learning
2026-12-02 13:34 | AI use | agents on 2 PCs | 2 chiefs Opus high, 3 workers each Opus medium; repo as channel | audit
2026-12-02 13:38 | Problem design | interface | CLI now; core is a plain Python API, web-wrappable later | M40 and M79
2026-12-02 13:38 | How to run it | language | Python 3, confirmed by M40 (was an agent proposal) | team knows it
2026-12-02 13:39 | Objective | objective | ECTS > prefs met > fewest days/gaps | a course beats a nicer week
2026-12-02 13:39 | Objective | objective order | the order is a CLI option | shows 'when the objective changes'
2026-12-02 13:39 | Objective | hard rules | no overlap, P1+P2, retake, unavailable hours, unwanted course/teacher | M79
2026-12-02 13:39 | Objective | page overlays (lunch, prayer, dean) | ignored for students | cards already respect them
2026-12-02 13:39 | Input | input format | one JSON profile file, fields in contracts/CONTRACT.md | no extra library
2026-12-02 13:39 | Objective | elective count | student gives a count per group, default 0 | the page does not say; M79
2026-12-02 13:39 | Objective | retake does not fit (Q8) | drop own-year course with least ECTS, list in not_placed | M79
2026-12-02 13:39 | Data | parsing approach | BeautifulSoup over card data-* + tooltip for ECTS | stable structure; M79
