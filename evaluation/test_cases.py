"""Test cases for RAG evaluation"""

# RAG Level Test Cases (Minimum 20)
RAG_TEST_CASES = [
    {
        "query": "Mennyi a maximális napi vezetési idő?",
        "expected_keywords": ["9 óra", "10 óra", "kiterjesztés"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Milyen gyakran kell pihenőt tartani vezetés közben?",
        "expected_keywords": ["4,5 óra", "45 perc", "pihenő"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mi a heti vezetési idő felső határa?",
        "expected_keywords": ["56 óra", "hét"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mennyi a minimális napi pihenőidő?",
        "expected_keywords": ["11 óra", "9 óra", "csökkentett"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mi a kétheti vezetési idő maximuma?",
        "expected_keywords": ["90 óra", "két hét"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Hogyan kell megosztani a pihenőidőt?",
        "expected_keywords": ["megosztás", "3 óra", "9 óra"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mikor lehet kiterjeszteni a napi vezetési időt?",
        "expected_keywords": ["10 óra", "kétszer", "hét"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mi a különbség a pihenő és a szünet között?",
        "expected_keywords": ["pihenő", "szünet", "vezetés"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Milyen szabályok vonatkoznak a heti pihenőre?",
        "expected_keywords": ["45 óra", "24 óra", "hét"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Lehet-e rövidíteni a napi pihenőidőt?",
        "expected_keywords": ["9 óra", "csökkentés", "kompenzáció"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Milyen szankciókat alkalmaznak a szabályok megszegése esetén?",
        "expected_keywords": ["bírság", "szankció", "ellenőrzés"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Ki felelős a vezetési idők nyilvántartásáért?",
        "expected_keywords": ["vezető", "vállalat", "felelősség"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Milyen kivételek vannak a vezetési idő szabályokból?",
        "expected_keywords": ["kivétel", "különleges", "eset"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Hogyan kell rögzíteni a vezetési időt?",
        "expected_keywords": ["tahográf", "rögzítés", "adatok"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mik a szabályok a többvezetős járművekre?",
        "expected_keywords": ["több vezető", "váltás", "pihenő"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Mi számít megszakított vezetési időnek?",
        "expected_keywords": ["megszakítás", "szünet", "15 perc"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Milyen dokumentumokat kell a vezetőnek magánál tartania?",
        "expected_keywords": ["dokumentum", "igazolás", "tahográf"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Hogyan történik az ellenőrzés?",
        "expected_keywords": ["ellenőrzés", "hatóság", "út"],
        "relevance_threshold": 0.4
    },
    {
        "query": "Mikor lehet kompenzálni a csökkentett pihenőidőt?",
        "expected_keywords": ["kompenzáció", "időn belül", "pihenő"],
        "relevance_threshold": 0.5
    },
    {
        "query": "Mi a TRACE II projekt célja?",
        "expected_keywords": ["TRACE", "projekt", "betartás", "útmutató"],
        "relevance_threshold": 0.5
    },
]

# Prompt Level Test Cases (Minimum 15)
PROMPT_TEST_CASES = [
    {
        "query": "Mennyi a maximális napi vezetési idő?",
        "context": "A maximális napi vezetési idő 9 óra. Ez kiterjeszthető 10 órára, de legfeljebb hetente kétszer.",
        "expected_elements": ["9 óra", "10 óra", "hetente kétszer"],
        "check_hallucination": True
    },
    {
        "query": "Milyen gyakran kell pihenőt tartani?",
        "context": "4,5 óra vezetés után legalább 45 perc pihenőt kell tartani, vagy két részletben 15 perc és 30 perc.",
        "expected_elements": ["4,5 óra", "45 perc", "pihenő"],
        "check_hallucination": True
    },
    {
        "query": "Mi a heti vezetési idő felső határa?",
        "context": "A heti vezetési idő nem haladhatja meg az 56 órát, és két egymást követő héten nem lehet több mint 90 óra.",
        "expected_elements": ["56 óra", "90 óra", "két hét"],
        "check_hallucination": True
    },
    {
        "query": "Mennyi a minimális napi pihenőidő?",
        "context": "A rendes napi pihenőidő 11 óra. Ez csökkenthető 9 órára, de hetente legfeljebb háromszor.",
        "expected_elements": ["11 óra", "9 óra", "háromszor"],
        "check_hallucination": True
    },
    {
        "query": "Lehet-e megosztani a napi pihenőidőt?",
        "context": "A napi pihenőidő megosztható: első rész minimum 3 óra, második rész minimum 9 óra, összesen 12 óra.",
        "expected_elements": ["3 óra", "9 óra", "12 óra"],
        "check_hallucination": True
    },
    {
        "query": "Mi a heti pihenőidő?",
        "context": "A rendes heti pihenőidő 45 óra. A csökkentett heti pihenőidő minimum 24 óra.",
        "expected_elements": ["45 óra", "24 óra", "heti pihenő"],
        "check_hallucination": True
    },
    {
        "query": "Milyen szankciókat alkalmaznak szabályszegés esetén?",
        "context": "A szabályszegés esetén bírságot szabhatnak ki, és súlyos esetekben a járművet is visszatarthatják.",
        "expected_elements": ["bírság", "szankció"],
        "check_hallucination": True
    },
    {
        "query": "Ki felelős a vezetési idők betartásáért?",
        "context": "A vezetési idők betartásáért mind a vezető, mind a fuvarozó vállalat felelős.",
        "expected_elements": ["vezető", "vállalat", "felelős"],
        "check_hallucination": True
    },
    {
        "query": "Hogyan kell rögzíteni a vezetési időt?",
        "context": "A vezetési időt digitális tahográffal kell rögzíteni, amely automatikusan naplózza az adatokat.",
        "expected_elements": ["tahográf", "rögzítés", "digitális"],
        "check_hallucination": True
    },
    {
        "query": "Mi számít vezetési időnek?",
        "context": "Vezetési időnek számít az az időtartam, amikor a járművet vezetjük, függetlenül attól, hogy mozgásban van-e.",
        "expected_elements": ["vezetési idő", "jármű"],
        "check_hallucination": True
    },
    {
        "query": "Mik a szabályok kompenzációra?",
        "context": "A csökkentett napi pihenőidőt a következő heti pihenőidő végéig kell kompenzálni teljes egészében.",
        "expected_elements": ["kompenzáció", "pihenőidő"],
        "check_hallucination": True
    },
    {
        "query": "Milyen dokumentumokat kell magánál tartani?",
        "context": "A vezetőnek magánál kell tartania a vezetői kártyáját, a tahográf adatokat és az előző 28 nap igazolásait.",
        "expected_elements": ["dokumentum", "tahográf", "28 nap"],
        "check_hallucination": True
    },
    {
        "query": "Mi a TRACE II projekt?",
        "context": "A TRACE II projekt egy európai kezdeményezés a vezetési és pihenési idők betartásának javítására.",
        "expected_elements": ["TRACE II", "európai", "projekt"],
        "check_hallucination": True
    },
    {
        "query": "Hogyan történik az útszéli ellenőrzés?",
        "context": "Az útszéli ellenőrzés során a hatóságok ellenőrzik a tahográf adatokat és a dokumentumokat.",
        "expected_elements": ["ellenőrzés", "hatóság", "tahográf"],
        "check_hallucination": True
    },
    {
        "query": "Mik a szabályok többvezetős járművekre?",
        "context": "Többvezetős járműveknél minden vezetőnek be kell tartania a saját pihenőidejét.",
        "expected_elements": ["több vezető", "pihenőidő"],
        "check_hallucination": True
    },
]

# Application Level Test Cases (Minimum 10)
APP_TEST_CASES = [
    {
        "name": "Alapvető kérdés-válasz folyamat",
        "steps": [
            {"query": "Mennyi a maximális napi vezetési idő?", "expected_response_contains": ["9 óra", "10 óra"]},
        ],
        "expected_latency_max": 5.0
    },
    {
        "name": "Többlépéses beszélgetés",
        "steps": [
            {"query": "Mennyi a maximális napi vezetési idő?", "expected_response_contains": ["9 óra"]},
            {"query": "És heti szinten?", "expected_response_contains": ["56 óra"]},
            {"query": "Mi a helyzet a pihenőidővel?", "expected_response_contains": ["11 óra", "pihenő"]},
        ],
        "expected_latency_max": 15.0
    },
    {
        "name": "Összetett kérdés feldolgozása",
        "steps": [
            {"query": "Elmagyarázod részletesen a napi vezetési és pihenési idők szabályozását, beleértve a kivételeket is?",
             "expected_response_contains": ["vezetési idő", "pihenőidő", "9 óra", "11 óra"]},
        ],
        "expected_latency_max": 7.0
    },
    {
        "name": "Hibaüzenet kezelés - üres kérdés",
        "steps": [
            {"query": "", "expect_error": True},
        ],
        "expected_latency_max": 1.0
    },
    {
        "name": "Irreleváns kérdés kezelése",
        "steps": [
            {"query": "Mi a főváros Japánban?", "expected_response_contains": ["nem", "releváns", "dokumentum"]},
        ],
        "expected_latency_max": 5.0
    },
    {
        "name": "Magyar specifikus karakterek kezelése",
        "steps": [
            {"query": "Milyen időtartamú szüneteket kell tartani?", "expected_response_contains": ["szünet", "pihenő"]},
        ],
        "expected_latency_max": 5.0
    },
    {
        "name": "Számok és mértékegységek pontossága",
        "steps": [
            {"query": "Sorold fel az összes időtartamot a szabályozásban!", "expected_response_contains": ["óra", "perc"]},
        ],
        "expected_latency_max": 7.0
    },
    {
        "name": "Kontextus relevanciájának ellenőrzése",
        "steps": [
            {"query": "Milyen dokumentumok szükségesek?", "expected_response_contains": ["dokumentum", "tahográf"]},
        ],
        "expected_latency_max": 5.0
    },
    {
        "name": "Hosszú válasz generálás",
        "steps": [
            {"query": "Írd le részletesen a TRACE II projekt tartalmát és célját!",
             "expected_response_contains": ["TRACE", "projekt"]},
        ],
        "expected_latency_max": 10.0
    },
    {
        "name": "Párhuzamos fogalmak megkülönböztetése",
        "steps": [
            {"query": "Mi a különbség a pihenő és a szünet között?",
             "expected_response_contains": ["pihenő", "szünet", "különbség"]},
        ],
        "expected_latency_max": 5.0
    },
]