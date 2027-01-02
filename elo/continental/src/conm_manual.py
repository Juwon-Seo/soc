"""Hand-typed rows for the small competitions (one or two matches per edition).

Source: RSSSF pages (sacups/recopa*.html + recopa overview, tablest/toyota*.html,
tablesf/fifa-wcc*.html, tablesi/intam*.html); dates/extra time checked against
English Wikipedia (Intercontinental Cup and Club World Cup articles).
Rows between clubs of the same country are kept here too and dropped by conm_build.py.
Fields: comp, season, date, round, home, home_cc, away, away_cc, hg, ag, aet, neutral
"""

_REC = """
1989|1989-01-31|F|Nacional|URU|Racing Club|ARG|1|0|0|0
1989|1989-02-06|F|Racing Club|ARG|Nacional|URU|0|0|0|0
1990|1990-03-17|F|Boca Juniors|ARG|Atlético Nacional|COL|1|0|0|1
1992|1992-04-19|F|Colo Colo|CHI|Cruzeiro|BRA|0|0|0|1
1993|1993-09-22|F|São Paulo|BRA|Cruzeiro|BRA|0|0|0|0
1993|1993-09-29|F|Cruzeiro|BRA|São Paulo|BRA|0|0|0|0
1994|1994-04-03|F|São Paulo|BRA|Botafogo|BRA|3|1|0|1
1995|1995-04-09|F|Independiente|ARG|Vélez Sarsfield|ARG|1|0|0|1
1996|1996-04-07|F|Grêmio|BRA|Independiente|ARG|4|1|0|1
1997|1997-04-13|F|Vélez Sarsfield|ARG|River Plate|ARG|1|1|0|1
2003|2003-07-12|F|Olimpia|PAR|San Lorenzo de Almagro|ARG|2|0|0|1
2004|2004-09-07|F|Cienciano|PER|Boca Juniors|ARG|1|1|0|1
2005|2005-08-24|F|Boca Juniors|ARG|Once Caldas|COL|3|1|0|0
2005|2005-08-31|F|Once Caldas|COL|Boca Juniors|ARG|2|1|0|0
2006|2006-09-07|F|Boca Juniors|ARG|São Paulo|BRA|2|1|0|0
2006|2006-09-14|F|São Paulo|BRA|Boca Juniors|ARG|2|2|0|0
2007|2007-05-31|F|Pachuca|MEX|Internacional|BRA|2|1|0|0
2007|2007-06-07|F|Internacional|BRA|Pachuca|MEX|4|0|0|0
2008|2008-08-13|F|Arsenal|ARG|Boca Juniors|ARG|1|3|0|0
2008|2008-08-27|F|Boca Juniors|ARG|Arsenal|ARG|2|2|0|0
2009|2009-06-25|F|Internacional|BRA|LDU de Quito|ECU|0|1|0|0
2009|2009-07-09|F|LDU de Quito|ECU|Internacional|BRA|3|0|0|0
2010|2010-08-25|F|LDU de Quito|ECU|Estudiantes (La Plata)|ARG|2|1|0|0
2010|2010-09-08|F|Estudiantes (La Plata)|ARG|LDU de Quito|ECU|0|0|0|0
2011|2011-08-10|F|Independiente|ARG|Internacional|BRA|2|1|0|0
2011|2011-08-24|F|Internacional|BRA|Independiente|ARG|3|1|0|0
2012|2012-08-22|F|Universidad de Chile|CHI|Santos|BRA|0|0|0|0
2012|2012-09-26|F|Santos|BRA|Universidad de Chile|CHI|2|0|0|0
2013|2013-07-03|F|São Paulo|BRA|Corinthians|BRA|1|2|0|0
2013|2013-07-17|F|Corinthians|BRA|São Paulo|BRA|2|0|0|0
2014|2014-07-16|F|Lanús|ARG|Atlético Mineiro|BRA|0|1|0|0
2014|2014-07-23|F|Atlético Mineiro|BRA|Lanús|ARG|4|3|1|0
2015|2015-02-06|F|River Plate|ARG|San Lorenzo de Almagro|ARG|1|0|0|0
2015|2015-02-11|F|San Lorenzo de Almagro|ARG|River Plate|ARG|0|1|0|0
2016|2016-08-18|F|Independiente Santa Fe|COL|River Plate|ARG|0|0|0|0
2016|2016-08-25|F|River Plate|ARG|Independiente Santa Fe|COL|2|1|0|0
"""
# Recopa 1997 (Cruzeiro v River Plate, Aug/Sep 1999) was played inside the Copa Mercosur 1999
# group stage and is listed there (MER 1999) only, to avoid counting the matches twice.

_ICC = """
1985|1985-12-08|F|Juventus|ITA|Argentinos Juniors|ARG|2|2|1|1
1986|1986-12-14|F|River Plate|ARG|Steaua București|ROU|1|0|0|1
1987|1987-12-13|F|Porto|POR|Peñarol|URU|2|1|1|1
1988|1988-12-11|F|PSV Eindhoven|NED|Nacional|URU|2|2|1|1
1989|1989-12-17|F|Milan|ITA|Atlético Nacional|COL|1|0|1|1
1990|1990-12-09|F|Milan|ITA|Olimpia|PAR|3|0|0|1
1991|1991-12-08|F|Crvena zvezda|YUG|Colo Colo|CHI|3|0|0|1
1992|1992-12-12|F|Barcelona|ESP|São Paulo|BRA|1|2|0|1
1993|1993-12-12|F|Milan|ITA|São Paulo|BRA|2|3|0|1
1994|1994-12-01|F|Milan|ITA|Vélez Sarsfield|ARG|0|2|0|1
1995|1995-11-28|F|Ajax|NED|Grêmio|BRA|0|0|1|1
1996|1996-11-26|F|Juventus|ITA|River Plate|ARG|1|0|0|1
1997|1997-12-02|F|Borussia Dortmund|GER|Cruzeiro|BRA|2|0|0|1
1998|1998-12-01|F|Real Madrid|ESP|Vasco da Gama|BRA|2|1|0|1
1999|1999-11-30|F|Manchester United|ENG|Palmeiras|BRA|1|0|0|1
2000|2000-11-28|F|Boca Juniors|ARG|Real Madrid|ESP|2|1|0|1
2001|2001-11-27|F|Bayern München|GER|Boca Juniors|ARG|1|0|1|1
2002|2002-12-03|F|Real Madrid|ESP|Olimpia|PAR|2|0|0|1
2003|2003-12-14|F|Boca Juniors|ARG|Milan|ITA|1|1|1|1
2004|2004-12-12|F|Once Caldas|COL|Porto|POR|0|0|1|1
"""

# Copa Interamericana (CONMEBOL v CONCACAF), season = edition year as RSSSF/Wikipedia name it
_INT = """
1985|1986-12-10|F|Defence Force|TRI|Argentinos Juniors|ARG|0|1|0|0
1986|1987-07-25|F|Alajuelense|CRC|River Plate|ARG|0|0|0|0
1986|1987-08-16|F|River Plate|ARG|Alajuelense|CRC|3|0|0|0
1988|1989-03-05|F|Olimpia|HON|Nacional|URU|1|1|0|0
1988|1989-03-29|F|Nacional|URU|Olimpia|HON|4|0|0|0
1989|1990-07-25|F|Atlético Nacional|COL|Pumas UNAM|MEX|2|0|0|0
1989|1990-08-01|F|Pumas UNAM|MEX|Atlético Nacional|COL|1|4|0|0
1990|1991-10-01|F|Olimpia|PAR|América|MEX|1|1|0|0
1990|1991-10-12|F|América|MEX|Olimpia|PAR|2|1|0|0
1991|1992-09-09|F|Puebla|MEX|Colo Colo|CHI|1|4|0|0
1991|1992-09-23|F|Colo Colo|CHI|Puebla|MEX|3|1|0|0
1993|1994-09-15|F|Saprissa|CRC|Universidad Católica|CHI|3|1|0|0
1993|1994-11-01|F|Universidad Católica|CHI|Saprissa|CRC|5|1|1|0
1994|1996-02-17|F|Cartaginés|CRC|Vélez Sarsfield|ARG|0|0|0|0
1994|1996-02-24|F|Vélez Sarsfield|ARG|Cartaginés|CRC|2|0|0|0
1995|1997-04-03|F|Saprissa|CRC|Atlético Nacional|COL|2|3|0|0
1998|1998-11-14|F|DC United|USA|Vasco da Gama|BRA|0|1|0|0
1998|1998-12-05|F|Vasco da Gama|BRA|DC United|USA|0|2|0|1
"""
# 1998 2nd leg: Vasco's home leg was played at Lockhart Stadium, Fort Lauderdale (USA).

# FIFA Club World Cup. host-country clubs are written as home with neutral=0.
_CWC = """
2000|2000-01-05|GS|Al-Nassr|KSA|Real Madrid|ESP|1|3|0|1
2000|2000-01-05|GS|Corinthians|BRA|Raja Casablanca|MAR|2|0|0|0
2000|2000-01-07|GS|Raja Casablanca|MAR|Al-Nassr|KSA|3|4|0|1
2000|2000-01-07|GS|Corinthians|BRA|Real Madrid|ESP|2|2|0|0
2000|2000-01-10|GS|Real Madrid|ESP|Raja Casablanca|MAR|3|2|0|1
2000|2000-01-10|GS|Corinthians|BRA|Al-Nassr|KSA|2|0|0|0
2000|2000-01-06|GS|Manchester United|ENG|Necaxa|MEX|1|1|0|1
2000|2000-01-06|GS|Vasco da Gama|BRA|South Melbourne|AUS|2|0|0|0
2000|2000-01-08|GS|Necaxa|MEX|South Melbourne|AUS|3|1|0|1
2000|2000-01-08|GS|Vasco da Gama|BRA|Manchester United|ENG|3|1|0|0
2000|2000-01-11|GS|South Melbourne|AUS|Manchester United|ENG|0|2|0|1
2000|2000-01-11|GS|Vasco da Gama|BRA|Necaxa|MEX|2|1|0|0
2000|2000-01-14|3P|Real Madrid|ESP|Necaxa|MEX|1|1|1|1
2000|2000-01-14|F|Vasco da Gama|BRA|Corinthians|BRA|0|0|1|0
2005|2005-12-11|QF|Al-Ittihad|KSA|Al-Ahly|EGY|1|0|0|1
2005|2005-12-12|QF|Saprissa|CRC|Sydney FC|AUS|1|0|0|1
2005|2005-12-14|SF|Al-Ittihad|KSA|São Paulo|BRA|2|3|0|1
2005|2005-12-15|SF|Saprissa|CRC|Liverpool|ENG|0|3|0|1
2005|2005-12-16|5P|Al-Ahly|EGY|Sydney FC|AUS|1|2|0|1
2005|2005-12-18|3P|Al-Ittihad|KSA|Saprissa|CRC|2|3|0|1
2005|2005-12-18|F|São Paulo|BRA|Liverpool|ENG|1|0|0|1
2006|2006-12-10|QF|Auckland City|NZL|Al-Ahly|EGY|0|2|0|1
2006|2006-12-11|QF|Jeonbuk Hyundai Motors|KOR|América|MEX|0|1|0|1
2006|2006-12-13|SF|Al-Ahly|EGY|Internacional|BRA|1|2|0|1
2006|2006-12-14|SF|América|MEX|Barcelona|ESP|0|4|0|1
2006|2006-12-15|5P|Auckland City|NZL|Jeonbuk Hyundai Motors|KOR|0|3|0|1
2006|2006-12-17|3P|Al-Ahly|EGY|América|MEX|2|1|0|1
2006|2006-12-17|F|Internacional|BRA|Barcelona|ESP|1|0|0|1
2007|2007-12-07|PO|Sepahan|IRN|Waitakere United|NZL|3|1|0|1
2007|2007-12-09|QF|Étoile du Sahel|TUN|Pachuca|MEX|1|0|0|1
2007|2007-12-10|QF|Urawa Red Diamonds|JPN|Sepahan|IRN|3|1|0|0
2007|2007-12-12|SF|Étoile du Sahel|TUN|Boca Juniors|ARG|0|1|0|1
2007|2007-12-13|SF|Urawa Red Diamonds|JPN|Milan|ITA|0|1|0|0
2007|2007-12-16|3P|Urawa Red Diamonds|JPN|Étoile du Sahel|TUN|2|2|0|0
2007|2007-12-16|F|Boca Juniors|ARG|Milan|ITA|2|4|0|1
2008|2008-12-11|PO|Adelaide United|AUS|Waitakere United|NZL|2|1|0|1
2008|2008-12-13|QF|Al-Ahly|EGY|Pachuca|MEX|2|4|1|1
2008|2008-12-14|QF|Gamba Osaka|JPN|Adelaide United|AUS|1|0|0|0
2008|2008-12-17|SF|Pachuca|MEX|LDU de Quito|ECU|0|2|0|1
2008|2008-12-18|SF|Gamba Osaka|JPN|Manchester United|ENG|3|5|0|0
2008|2008-12-18|5P|Al-Ahly|EGY|Adelaide United|AUS|0|1|0|1
2008|2008-12-21|3P|Gamba Osaka|JPN|Pachuca|MEX|1|0|0|0
2008|2008-12-21|F|LDU de Quito|ECU|Manchester United|ENG|0|1|0|1
2009|2009-12-09|PO|Al-Ahli|UAE|Auckland City|NZL|0|2|0|0
2009|2009-12-11|QF|TP Mazembe|COD|Pohang Steelers|KOR|1|2|0|1
2009|2009-12-12|QF|Auckland City|NZL|Atlante|MEX|0|3|0|1
2009|2009-12-15|SF|Pohang Steelers|KOR|Estudiantes (La Plata)|ARG|1|2|0|1
2009|2009-12-16|SF|Atlante|MEX|Barcelona|ESP|1|3|0|1
2009|2009-12-16|5P|TP Mazembe|COD|Auckland City|NZL|2|3|0|1
2009|2009-12-19|3P|Pohang Steelers|KOR|Atlante|MEX|1|1|0|1
2009|2009-12-19|F|Estudiantes (La Plata)|ARG|Barcelona|ESP|1|2|1|1
2010|2010-12-08|PO|Al-Wahda|UAE|Hekari United|PNG|3|0|0|0
2010|2010-12-10|QF|TP Mazembe|COD|Pachuca|MEX|1|0|0|1
2010|2010-12-11|QF|Al-Wahda|UAE|Seongnam Ilhwa Chunma|KOR|1|4|0|0
2010|2010-12-14|SF|Internacional|BRA|TP Mazembe|COD|0|2|0|1
2010|2010-12-15|SF|Internazionale|ITA|Seongnam Ilhwa Chunma|KOR|3|0|0|1
2010|2010-12-15|5P|Al-Wahda|UAE|Pachuca|MEX|2|2|0|0
2010|2010-12-18|3P|Internacional|BRA|Seongnam Ilhwa Chunma|KOR|4|2|0|1
2010|2010-12-18|F|TP Mazembe|COD|Internazionale|ITA|0|3|0|1
2011|2011-12-08|PO|Kashiwa Reysol|JPN|Auckland City|NZL|2|0|0|0
2011|2011-12-11|QF|Kashiwa Reysol|JPN|Monterrey|MEX|1|1|1|0
2011|2011-12-11|QF|Espérance de Tunis|TUN|Al-Sadd|QAT|1|2|0|1
2011|2011-12-14|SF|Kashiwa Reysol|JPN|Santos|BRA|1|3|0|0
2011|2011-12-15|SF|Al-Sadd|QAT|Barcelona|ESP|0|4|0|1
2011|2011-12-14|5P|Monterrey|MEX|Espérance de Tunis|TUN|3|2|0|1
2011|2011-12-18|3P|Kashiwa Reysol|JPN|Al-Sadd|QAT|0|0|0|0
2011|2011-12-18|F|Barcelona|ESP|Santos|BRA|4|0|0|1
2012|2012-12-06|PO|Sanfrecce Hiroshima|JPN|Auckland City|NZL|1|0|0|0
2012|2012-12-09|QF|Ulsan Hyundai|KOR|Monterrey|MEX|1|3|0|1
2012|2012-12-09|QF|Sanfrecce Hiroshima|JPN|Al-Ahly|EGY|1|2|0|0
2012|2012-12-12|SF|Al-Ahly|EGY|Corinthians|BRA|0|1|0|1
2012|2012-12-13|SF|Monterrey|MEX|Chelsea|ENG|1|3|0|1
2012|2012-12-12|5P|Sanfrecce Hiroshima|JPN|Ulsan Hyundai|KOR|3|2|0|0
2012|2012-12-16|3P|Al-Ahly|EGY|Monterrey|MEX|0|2|0|1
2012|2012-12-16|F|Corinthians|BRA|Chelsea|ENG|1|0|0|1
2013|2013-12-11|PO|Raja Casablanca|MAR|Auckland City|NZL|2|1|0|0
2013|2013-12-14|QF|Guangzhou Evergrande|CHN|Al-Ahly|EGY|2|0|0|1
2013|2013-12-14|QF|Raja Casablanca|MAR|Monterrey|MEX|2|1|1|0
2013|2013-12-17|SF|Guangzhou Evergrande|CHN|Bayern München|GER|0|3|0|1
2013|2013-12-18|SF|Raja Casablanca|MAR|Atlético Mineiro|BRA|3|1|0|0
2013|2013-12-18|5P|Al-Ahly|EGY|Monterrey|MEX|1|5|0|1
2013|2013-12-21|3P|Guangzhou Evergrande|CHN|Atlético Mineiro|BRA|2|3|0|1
2013|2013-12-21|F|Raja Casablanca|MAR|Bayern München|GER|0|2|0|0
2014|2014-12-10|PO|Moghreb Tétouan|MAR|Auckland City|NZL|0|0|1|0
2014|2014-12-13|QF|ES Sétif|ALG|Auckland City|NZL|0|1|0|1
2014|2014-12-13|QF|Cruz Azul|MEX|Western Sydney Wanderers|AUS|3|1|1|1
2014|2014-12-16|SF|Real Madrid|ESP|Cruz Azul|MEX|4|0|0|1
2014|2014-12-17|SF|San Lorenzo de Almagro|ARG|Auckland City|NZL|2|1|1|1
2014|2014-12-17|5P|ES Sétif|ALG|Western Sydney Wanderers|AUS|2|2|0|1
2014|2014-12-20|3P|Cruz Azul|MEX|Auckland City|NZL|1|1|0|1
2014|2014-12-20|F|Real Madrid|ESP|San Lorenzo de Almagro|ARG|2|0|0|1
2015|2015-12-10|PO|Sanfrecce Hiroshima|JPN|Auckland City|NZL|2|0|0|0
2015|2015-12-13|QF|América|MEX|Guangzhou Evergrande|CHN|1|2|0|1
2015|2015-12-13|QF|Sanfrecce Hiroshima|JPN|TP Mazembe|COD|3|0|0|0
2015|2015-12-16|SF|Sanfrecce Hiroshima|JPN|River Plate|ARG|0|1|0|0
2015|2015-12-17|SF|Barcelona|ESP|Guangzhou Evergrande|CHN|3|0|0|1
2015|2015-12-16|5P|América|MEX|TP Mazembe|COD|2|1|0|1
2015|2015-12-20|3P|Sanfrecce Hiroshima|JPN|Guangzhou Evergrande|CHN|2|1|0|0
2015|2015-12-20|F|River Plate|ARG|Barcelona|ESP|0|3|0|1
2016|2016-12-08|PO|Kashima Antlers|JPN|Auckland City|NZL|2|1|0|0
2016|2016-12-11|QF|Jeonbuk Hyundai Motors|KOR|América|MEX|1|2|0|1
2016|2016-12-11|QF|Kashima Antlers|JPN|Mamelodi Sundowns|RSA|2|0|0|0
2016|2016-12-14|SF|Kashima Antlers|JPN|Atlético Nacional|COL|3|0|0|0
2016|2016-12-15|SF|América|MEX|Real Madrid|ESP|0|2|0|1
2016|2016-12-14|5P|Jeonbuk Hyundai Motors|KOR|Mamelodi Sundowns|RSA|4|1|0|1
2016|2016-12-18|3P|Atlético Nacional|COL|América|MEX|2|2|0|1
2016|2016-12-18|F|Kashima Antlers|JPN|Real Madrid|ESP|2|4|1|0
"""


def _rows(comp, text):
    out = []
    for ln in text.strip().split('\n'):
        p = ln.split('|')
        out.append(dict(comp=comp, season=int(p[0]), date=p[1], round=p[2], home=p[3], home_cc=p[4],
                        away=p[5], away_cc=p[6], hg=int(p[7]), ag=int(p[8]), aet=int(p[9]),
                        neutral=int(p[10]), src='rsssf'))
    return out


ROWS = _rows('REC', _REC) + _rows('ICC', _ICC) + _rows('INT', _INT) + _rows('CWC', _CWC)
