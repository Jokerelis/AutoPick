# AutoPick – automobilių nuomos ir rezervacijų sistema

**AutoPick** – universiteto programų sistemų projektavimo kursinio darbo prototipas, įgyvendinantis kelioms automobilių nuomos įmonėms skirtą SaaS (angl. *Software as a Service*) sistemą. Klientai gali rezervuoti automobilius, o administratoriai – valdyti savo įmonės automobilius, rezervacijas ir kainodaros nustatymus.

## Technologijos

- **Frontend:** React, Vite, Bootstrap.
- **Backend:** Python 3.12, FastAPI, Pydantic.
- **Duomenų bazė:** SQLite, SQLAlchemy ORM.
- **Autentifikacija:** BCrypt ir JWT (PyJWT).
- **AI rekomendacijos:** OpenAI API.
- **Testavimas:** pytest, HTTPX.
- **Konteinerizacija:** Docker, Docker Compose.

## Sistemos funkcionalumas

### Klientas (CLIENT)

- Prisijungia su naudotojo vardu ir slaptažodžiu.
- Peržiūri savo įmonės automobilių katalogą.
- Rezervuoja automobilį pasirinktam laikotarpiui.
- Gauna automatiškai apskaičiuotą nuomos kainą.
- Kilus rezervacijos konfliktui, gauna alternatyvių automobilių rekomendacijas.
- Peržiūri ir pašalina savo rezervacijas (`My reservations`).

### Administratorius (ADMIN)

- Peržiūri, prideda, redaguoja ir šalina savo įmonės automobilius.
- Keičia įmonės savaitgalio antkainį.
- Peržiūri ir pašalina savo įmonės rezervacijas.
- Mato rezervacijas sukūrusių naudotojų vardus.

Automobilio, turinčio rezervacijų, pašalinti negalima. Rezervacijos pašalinimas ištrina jos įrašą iš duomenų bazės.

## Sistemos paleidimas

### Reikalavimai

- Įdiegtas ir paleistas Docker Desktop (arba Docker Engine su Docker Compose).
- Interneto ryšys konteinerių atvaizdams ir priklausomybėms atsisiųsti.
- OpenAI API raktas reikalingas tik norint naudoti AI rekomendacijas.

### 1. Konfigūracija

Projekto pagrindiniame kataloge sukurkite `.env` failą iš `env.example`:

```powershell
Copy-Item env.example .env
```

Sugeneruokite atsitiktinį JWT pasirašymo raktą. Jei kompiuteryje įdiegtas Python:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Į `.env` įrašykite sugeneruotą raktą ir pasirinkite AI nustatymus:

```dotenv
JWT_SECRET_KEY=your-generated-secret-key
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
AUTOPICK_AI_ENABLED=true
DATABASE_URL=sqlite:///autopick.db
```

| Kintamasis | Paskirtis |
|---|---|
| `JWT_SECRET_KEY` | JWT tokenų pasirašymas ir tikrinimas |
| `OPENAI_API_KEY` | OpenAI API raktas |
| `OPENAI_MODEL` | Rekomendacijoms naudojamas modelis |
| `AUTOPICK_AI_ENABLED` | AI rekomendacijų įjungimas arba išjungimas |
| `DATABASE_URL` | Duomenų bazės adresas; Docker Compose nustato konteinerio adresą |

Jei OpenAI rakto neturite, nustatykite `AUTOPICK_AI_ENABLED=false` ir palikite `OPENAI_API_KEY` tuščią. Sistema veiks naudodama atsarginį rekomendacijų algoritmą.

**Svarbu:** `.env` failo su tikrais raktais negalima kelti į GitHub. Jei `.env` jau sukonfigūruotas, jo perrašyti nereikia.

### 2. Paleidimas

Projekto pagrindiniame kataloge vykdykite:

```powershell
docker compose up --build
```

Docker Compose paleidžia du konteinerius. Backend konteineris automatiškai paruošia duomenų bazę bei demonstracinius duomenis, tada paleidžia FastAPI. Frontend konteineris paleidžia React sąsają.

| Paslauga | Adresas |
|---|---|
| Naudotojo sąsaja | http://localhost:5173 |
| REST API | http://127.0.0.1:8000 |
| Swagger API dokumentacija | http://127.0.0.1:8000/docs |

### 3. Sustabdymas

Paspauskite `Ctrl+C` terminale ir vykdykite:

```powershell
docker compose down
```

SQLite duomenų bazė saugoma `data/autopick.db` faile. Docker bind mount (`./data:/data`) leidžia išsaugoti duomenis tarp konteinerių paleidimų.

## Demonstracinės paskyros

| Įmonė | Naudotojo vardas | Slaptažodis | Rolė |
|---|---|---|---|
| Vilnius | `vilnius_admin` | `admin123` | ADMIN |
| Vilnius | `vilnius_client` | `client123` | CLIENT |
| Kaunas | `kaunas_admin` | `admin123` | ADMIN |
| Kaunas | `kaunas_client` | `client123` | CLIENT |

Paskyros automatiškai sukuriamos paleidžiant `app/seed.py`.

## SaaS ir duomenų izoliacija

Sistema naudoja bendrą backend ir duomenų bazę kelioms įmonėms (multi-tenancy). Įmonės atskiriamos logiškai naudojant `company_id`.

Prisijungimo metu BCrypt patikrina slaptažodį, o serveris išduoda HS256 algoritmu pasirašytą JWT tokeną, galiojantį 2 valandas. Frontend perduoda jį apsaugotose užklausose per `Authorization: Bearer <token>` antraštę. Serveris pagal tokeno naudotojo ID suranda naudotoją duomenų bazėje ir nustato jo įmonę bei rolę.

Duomenų užklausos ribojamos pagal autentifikuoto naudotojo įmonę. Klientų rezervacijų peržiūra ir pašalinimas papildomai ribojami pagal `user_id`. Administratoriaus teises tikrina backend, o ne vien naudotojo sąsaja.

- `401 Unauthorized` – nėra tinkamos autentifikacijos.
- `403 Forbidden` – nepakankamos teisės arba bandoma pasiekti kitą įmonę.
- `404 Not Found` – objektas nerastas arba neprieinamas pagal užklausos filtrus.
- `409 Conflict` – rezervacijos konfliktas arba automobilio pašalinimas, kai jis turi rezervacijų.

## Rezervavimo ir kainodaros taisyklės

Rezervuojant automobilį tikrinamos datos, automobilio būsena, persidengiančios patvirtintos rezervacijos, vairuotojo amžius (bent 20 metų) ir vairavimo stažas (bent 1 metai). Pabaigos data turi būti vėlesnė už pradžios datą, o pradžios data negali būti praeityje.

| Sąlyga | Kainos pokytis |
|---|---|
| Vairuotojas jaunesnis nei 25 metų | +15 % |
| Nuoma bent 7 dienoms | -10 % |
| Birželis–rugpjūtis: `Sport` arba `Convertible` | +15 % atitinkamoms dienoms |
| Gruodis–vasaris: `SUV` arba 4x4 | +15 % atitinkamoms dienoms |
| Tos pačios kategorijos prieinamų automobilių užimtumas įmonėje bent 80 % | +10 % |
| Šeštadienis arba sekmadienis | Įmonės nustatytas antkainis (pradžioje 0 %) |

Pabaigos data į nuomos dienų skaičių neįtraukiama. Pirmiausia skaičiuojamos atskirų dienų kainos su sezoniniu ir savaitgalio antkainiais, po to taikomas paklausos koeficientas, ilgos nuomos nuolaida ir jauno vairuotojo antkainis. Galutinė kaina suapvalinama iki dviejų skaitmenų po kablelio.

### Pagrindinis kokybės atributas – palaikomumas ir moduliškumas

Kainodaros taisyklės `app/pricing.py` atskirtos į savarankiškas funkcijas. Naujas savaitgalio antkainis įgyvendintas atskira `get_weekend_multiplier()` funkcija, nekeičiant ankstesnių kainodaros taisyklių funkcijų. Skaičiavimo funkcija papildyta naujos taisyklės taikymu. Įmonės antkainis saugomas `CompanySettings` modelyje ir naudojamas tiek rezervuojant, tiek skaičiuojant alternatyvų kainas.

## AI rekomendacijos

Jei automobilis neprieinamas, sistema suranda iki trijų laisvų tos pačios įmonės ir kategorijos automobilių. Alternatyvų kainos ir užimtumas apskaičiuojami backend.

OpenAI modeliui perduodamas patikrintų alternatyvų sąrašas ir pageidaujamas kėbulo tipas. Modelis pasirenka tinkamiausio automobilio ID pagal kėbulo tipą ir kainą. Backend patikrina, ar ID priklauso leistinoms alternatyvoms. Pasirinkta alternatyva perkeliama į sąrašo pradžią, o atsakymo šaltinis pažymimas `AI`.

Jei AI išjungtas, nepasiekiamas, grąžina netinkamą atsakymą arba nėra rakto, taikomas `Fallback`: alternatyvos rikiuojamos pagal mažiausią bendrą kainą. AI nekuria rezervacijų ir nekeičia kainų.

## Automatiniai testai

Norint testus paleisti vietinėje Python aplinkoje (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest tests -v
```

| Failas | Tikrinama logika |
|---|---|
| `test_pricing.py` | Kainodaros taisyklės ir savaitgalio antkainis |
| `test_demand.py` | Paklausos koeficientas |
| `test_alternatives.py` | Alternatyvių automobilių paieška |
| `test_ai.py` | AI pasirinkimas ir Fallback |
| `test_company_isolation.py` | Įmonių izoliacija ir prieigos kontrolė |
| `test_company_settings.py` | Individualių įmonių kainodaros nustatymų taikymas |

AI testuose naudojami imituoti atsakymai, todėl realus OpenAI API raktas nereikalingas. Rezervacijų peržiūros ir šalinimo prieigos kontrolę papildomai galima patikrinti rankiniu būdu.

## Demonstravimo scenarijus

1. Prisijunkite kaip `kaunas_client` ir rezervuokite Toyota Yaris būsimoms datoms.
2. Bandykite rezervuoti tą patį automobilį tomis pačiomis datomis. Sistema turi pateikti konfliktą ir, jei yra, alternatyvas bei rekomendacijos šaltinį.
3. Atidarykite `My reservations` ir peržiūrėkite sukurtą rezervaciją.
4. Prisijunkite kaip `kaunas_admin`, peržiūrėkite įmonės rezervacijas ir pakeiskite savaitgalio antkainį.
5. Prisijunkite kaip `vilnius_client` ir patikrinkite, kad Kauno rezervacija nerodoma. Per Swagger bandykite pasiekti kitos įmonės automobilių sąrašą – tikėtinas `403`.
6. Pašalinkite rezervaciją naudodami tinkamą paskyrą ir patikrinkite, ar pasirinktas laikotarpis vėl laisvas.

## Projekto struktūra

```text
Autopick/
├── app/
│   ├── main.py                 # REST API maršrutai
│   ├── auth.py                 # BCrypt, JWT ir prieigos kontrolė
│   ├── models.py               # SQLAlchemy modeliai
│   ├── schemas.py              # Pydantic schemos
│   ├── database.py             # Duomenų bazė ir sesijos
│   ├── seed.py                 # Pradiniai duomenys
│   ├── reservation_service.py  # Rezervacijų verslo logika
│   ├── pricing.py              # Kainodaros taisyklės
│   ├── demand.py               # Paklausos koeficientas
│   ├── company_settings.py     # Įmonės kainodaros nustatymai
│   ├── alternatives.py         # Alternatyvų paieška
│   └── ai_recommender.py       # AI rekomendacijos ir Fallback
├── frontend/                   # React naudotojo sąsaja
├── tests/                      # Automatiniai testai
├── data/                       # Vietinė Docker duomenų bazė
├── Dockerfile                  # Backend konteineris
├── compose.yaml                # Sistemos paleidimas
├── requirements.txt            # Python priklausomybės
├── env.example                 # Aplinkos kintamųjų pavyzdys
└── README.md
```
