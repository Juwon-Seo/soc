# -*- coding: utf-8 -*-
"""Team -> FIFA country code for Copa Libertadores 1985-2016 (RSSSF spellings).

Resolution order (lib_parse.resolve):
 1. OVERRIDES[(season, name)]
 2. group standings line of the same group: 'Name (City)' -> CITY
 3. country code printed on two-leg rows of the same season (exact name)
 4. COUNTRY[name]  (names that are ambiguous across countries are left out
    of COUNTRY on purpose: AMBIG)
"""
CITY = {
 'Aguascalientes':'MEX','Arequipa':'PER','Asunción':'PAR','Avellaneda':'ARG','Barinas':'VEN','Barquisimeto':'VEN',
 'Barranquilla':'COL','Belo Horiz.':'BRA','Belo Horizonte':'BRA','Belém':'BRA','Bogotá':'COL','Bs. Aires':'ARG',
 'Buenos Aires':'ARG','Calama':'CHI','Cali':'COL','Callao':'PER','Campinas':'BRA','Caracas':'VEN','Caxias do Sul':'BRA',
 'Cd. de México':'MEX','Chiclayo':'PER','Ciudad de México':'MEX','Cochabamba':'BOL','Coquimbo':'CHI','Curitiba':'BRA',
 'Cuzco':'PER','Córdoba':'ARG','El Salvador':'CHI','Goiânia':'BRA','Guadalajara':'MEX','Guayaquil':'ECU','Ibagué':'COL',
 'Itaugua':'PAR','Itauguá':'PAR','Jundiaí':'BRA','La Paz':'BOL','La Plata':'ARG','Lima':'PER','Manizales':'COL',
 'Maracaibo':'VEN','Medellín':'COL','Mendoza':'ARG','Milagro':'ECU','Milagros':'ECU','Monterrey':'MEX','Montevideo':'URU',
 'Mérida':'VEN','Oruro':'BOL','Porlamar':'VEN','Porto Alegre':'BRA','Pto. Ordaz':'VEN','Puerto La Cruz':'VEN',
 'Puerto Ordaz':'VEN','Quito':'ECU','Rancagua':'CHI','Recife':'BRA','Rio de Janeiro':'BRA','Riobamba':'ECU','Rosario':'ARG',
 'Salvador':'BRA','San Cristobal':'VEN','San Cristóbal':'VEN','San Luis Potosí':'MEX','Sangolquí':'ECU','Santa Cruz':'BOL',
 'Santa Fé':'ARG','Santiago':'CHI','Sta. Cruz':'BOL','Sucre':'BOL','São Paulo':'BRA','Talcahuano':'CHI','Torreón':'MEX',
 'Tuxtla Gutiérrez':'MEX','Valera':'VEN','Valparaíso':'CHI','Viña del Mar':'CHI',
 'Huánuco':'PER','Cajamarca':'PER','Potosí':'BOL','Cúcuta':'COL','Pasto':'COL','Tuluá':'COL','Cuenca':'ECU','Iquique':'CHI',
 # 1960-1984 pages (lib_parse_early.py)
 'Acarigua':'VEN','Santa Marta':'COL','Talca':'CHI','Puno':'PER','Ambato':'ECU','Talara':'PER',
}
AMBIG = {'América', 'Estudiantes', 'Nacional', 'River Plate', 'Universitario', 'Wanderers', 'Racing',
         'Guaraní', 'Guarani', 'Universidad Católica', 'Univ. Católica', 'Independiente', 'San José', 'Sport Boys'}
_C = {
'ARG': """Argentinos Jrs.|Argentinos Juniors|Ferro Carril Oeste|Boca Juniors|Independiente|Rosario Central|Newell's Old Boys|
San Lorenzo|San Lorenzo de Almagro|Racing Club|Vélez Sarsfield|Vélez Sársfield|Vélez Sarfield|Colón|Talleres|Gimnasia y Esgrima|
Lanús|Quilmes|Banfield|Arsenal|Estudiantes LP|Estudiantes-LP|Estudiantes (La Plata)|Godoy Cruz|Tigre|Huracán|Colón (Santa Fe)""",
'BRA': """Fluminense|Vasco da Gama|Bangu|Coritiba|Coritiba FC|São Paulo|São Paulo FC|Sport|Sport (Recife)|Internacional|Bahia|Grêmio|
Flamengo|Corinthians|Criciúma|Palmeiras|Cruzeiro|Botafogo|Atlético Mineiro|Atl. Mineiro|Atlético Paranaense|Juventude|São Caetano|
Paysandu|Paysandu SC|Santos|Santos FC|Santo Andre|Santo André|Santo André EC|Paulista FC|Goiás|Paraná""",
'BOL': """Blooming|Oriente Petrolero|Bolívar|Jorge Wilstermann|The Strongest|San José|Guabirá|Real Potosí|Universitario (Sucre)|Aurora|
Univ. de Sucre""",
'CHI': """Colo Colo|Magallanes|Cobresal|Univ. Católica|Universidad Católica|Cobreloa|Concepción|Deportes Concepción|Dep. Concepción|
Coquimbo|Univ. de Chile|Universidad de Chile|Unión Española|Santiago Wanderers|S. Wanderers|Univ. de Concepción|
Universidad de Concepción|Audax Italiano|Everton|Huachipato|Deportes Iquique|O'Higgins|Palestino|Cobresal""",
'COL': """Millonarios|Deportivo Cali|Atlético Nacional|Atl. Nacional|Medellín|Dep. Indep. Medellín|Atlético Junior|Atl. Junior|Junior|
Junior (Barranquilla)|Bucaramanga|Atlético Bucaramanga|Once Caldas|América de Cali|America de Cali|Tuluá|Independiente Medellín|
Indep. Medellín|Ind. Medellín|Deportes Tolima|Deportivo Pasto|Cúcuta Deportivo|Boyacá Chicó|Indep. Santa Fe|Indep, Santa Fe|
Independiente Santa Fe|América (Cali)""",
'ECU': """El Nacional|Nueve de Octubre|Barcelona|Deportivo Quito|Dep. Quito|Filanbanco|Emelec|LDU Quito|LDU (Quito)|Valdez S.C.|Espoli|
Olmedo|Deportivo Cuenca|Indep. José Terán|Independiente José Terán|Indep. del Valle|Independiente del Valle""",
'MEX': """Guadalajara|Monterrey|Necaxa|Atlas|Atlante|Cruz Azul|Morelia|Monarcas Morelia|Pumas UNAM|Santos Laguna|Pachuca CF|Pachuca|
Tigres UANL|Toluca|San Luis|Jaguares|Tijuana|León|Estudiantes Tecos""",
'PAR': """Guaraní|Cerro Porteño|Olimpia|Sol de América|Atlético Colegiales|Atl. Colegiales|12 de Octubre|.12 de Octubre|Libertad|
Sportivo Luqueño|Nacional (Asunción)|Nacional (A)|Nacional (A.)""",
'PER': """Sport Boys|Universitario|Universitario (Lima)|U.T. Cajamarca|Universidad Técnica Cajamarca|Alianza Lima|Alianza|
Col. San Agustín|Colégio San Agustín|Sporting Cristal|Unión Huaral|Cienciano|Coronel Bolognesi|Universidad San Martín|
Univ. San Martín|U. San Martín|Juan Aurich|León de Huánuco|Real Garcilaso|Melgar|Universidad César Vallejo""",
'URU': """Peñarol|Bella Vista|Wanderers|Montevideo Wanderers|M. Wanderers|Progreso|Danubio|Defensor Sporting|Cerro|Fénix|Rocha FC|
Nacional (Montevideo)|Nacional (M.)|Racing (Montevideo)|Liverpool|River Plate (Montevideo)""",
'VEN': """Táchira|Deportivo Táchira|Dep. Táchira|Nacional Táchira|Deportivo Italia|Dep. Italia|Deportivo ItalChacao|Marítimo|Mineros|
Mineros de Guayana|Pepeganga|Minervén|Caracas F.C.|Caracas FC|Caracas|Trujillanos|Univ. Los Andes|Universidad Los Andes|
Atlético Zulia|UA Maracaibo|Unión Atlético Maracaibo|Zamora|Deportivo Lara|Deportivo Anzoátegui|Estudiantes de Mérida""",
}
COUNTRY = {}
for cc, s in _C.items():
    for n in s.replace('\n', '').split('|'):
        n = n.strip()
        if n and n not in AMBIG:
            assert COUNTRY.get(n, cc) == cc, n
            COUNTRY[n] = cc
# 1960-1984 pages (lib_parse_early.py): names not decided by standings city
for n, cc in {'Deportivo Portugués': 'VEN', 'Portugues': 'VEN', 'Portuguesa': 'VEN', 'Valencia': 'VEN',
              'Defensor Arica': 'PER', 'Rangers': 'CHI', 'Unión San Felipe': 'CHI',
              'Independiente Sta. Fe': 'COL'}.items():
    assert COUNTRY.get(n, cc) == cc, n
    COUNTRY[n] = cc
ALIAS = {}
# (season, name) -> cc, only where neither standings nor knockout rows decide
OVERRIDES = {(2008, 'Univ. Católica'): 'CHI', (2008, 'Universidad Católica'): 'CHI',
             (1983, 'Nacional'): 'URU'}  # 1983 group 5: 'Nacional' = Montevideo, 'Nacional (Asunción)' written out
EXTRA = []
DROP = []

# (season, round, date, home as in RSSSF) -> corrected fields.
FIXES = {
 # 1985 final: RSSSF row lists América first, but Argentinos hosted the 1st leg (17 Oct, Buenos Aires) - Wikipedia + RSSSF overview
 (1985, 'final', '1985-10-17', 'América'): dict(home='Argentinos Juniors', hcc='ARG', away='América', acc='COL', hg=1, ag=0, src='rsssf+wikipedia'),
 (1985, 'final', '1985-10-22', 'Argentinos Juniors'): dict(home='América', hcc='COL', away='Argentinos Juniors', acc='ARG', hg=1, ag=0, src='rsssf+wikipedia'),
 (1985, 'final-playoff', '1985-10-24', 'Argentinos Juniors'): dict(neutral=1, aet=1, src='rsssf+wikipedia'),   # Asuncion, 1-1 aet
 (1987, 'final-playoff', '1987-10-31', 'Peñarol'): dict(neutral=1),                                          # Santiago
 (2008, 'final', '2008-07-02', 'Fluminense'): dict(aet=1, src='rsssf+wikipedia'),
 (2013, 'final', '2013-07-24', 'Atlético Mineiro'): dict(aet=1, src='rsssf+wikipedia'),
 # Colombian home matches moved abroad (CONMEBOL ban on matches in Colombia 1990-91), RSSSF footnotes
 (1990, 'qf', '1990-09-13', 'Atlético Nacional'): dict(neutral=1),     # replay in Santiago
 (1990, 'sf', '1990-09-20', 'Atlético Nacional'): dict(neutral=1),     # in Santiago
 (1991, 'group', '1991-04-05', 'Atlético Nacional'): dict(neutral=1),  # Miami
 (1991, 'group', '1991-04-05', 'América'): dict(neutral=1),            # Miami
 (1991, 'group', '1991-04-07', 'Atlético Nacional'): dict(neutral=1),  # Miami
 (1991, 'group', '1991-04-07', 'América'): dict(neutral=1),            # Miami
 (1991, 'r16', '1991-04-25', 'América'): dict(neutral=1),              # San Cristobal (VEN)
 (1991, 'r16', '1991-04-25', 'Atlético Nacional'): dict(neutral=1),    # San Cristobal (VEN)
 (1991, 'sf', '1991-05-17', 'Atlético Nacional'): dict(neutral=1),     # San Cristobal (VEN)
 (2007, 'group', '2007-04-05', 'Caracas FC'): dict(neutral=1),         # Cucuta, Colombia
}
