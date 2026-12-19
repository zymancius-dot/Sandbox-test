# Bendri kino klubo balsai

Reikia Python 3.10 ar naujesnės versijos. Projekto kataloge paleiskite
`python server.py` („Windows“ tinka ir `py server.py`).
Naršyklėje atverkite http://127.0.0.1:8000/ ir tą patį adresą privačiame lange.
Balsuokite abiejuose languose. Per 3 sekundes aktyviame lange turi matytis
bendra suma. Perkrovus puslapį ar serverį suma išlieka.
Automatiniai testai paleidžiami su `python -m unittest -v test_votes`.

Serveris pateikia ir puslapį, ir /votes API. Vien statinis HTML neveiks.
Numatytasis adresas pasiekiamas tik tame kompiuteryje.
Konfigūracija per aplinkos kintamuosius HOST, PORT ir VOTES_DB.
Pagal nutylėjimą balsai įrašomi į votes.sqlite3. Diegiant naudokite vieną
serverį su nuolatiniu disku ir HTTPS. Viešam naudojimui dar reikės prieigos
kontrolės ir balsavimo taisyklių. Naujas paspaudimas laikomas nauju balsu.
Pakartojus tą pačią užklausą po ryšio klaidos balsas nedubliuojamas.

Seni vietiniai naršyklių skaičiai į bendrą balsavimą neperkeliami,
nes jų kilmės ir dubliavimosi patikrinti negalima.
