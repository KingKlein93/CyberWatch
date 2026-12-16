import json, re, html, concurrent.futures, urllib.request
from datetime import datetime, timezone
from urllib.parse import urlencode
import feedparser
feeds=[]
def add(name,url,topic='Cyber'): feeds.append((name,url,topic))
for name,url in [('CERT-FR Alertes','https://www.cert.ssi.gouv.fr/alerte/feed/'),('CERT-FR Avis','https://www.cert.ssi.gouv.fr/avis/feed/'),('The Hacker News','https://feeds.feedburner.com/TheHackersNews'),('BleepingComputer','https://www.bleepingcomputer.com/feed/'),('KrebsOnSecurity','https://krebsonsecurity.com/feed/'),('SecurityWeek','https://www.securityweek.com/feed/'),('The Record','https://therecord.media/feed'),('SANS ISC','https://isc.sans.edu/rssfeed.xml'),('Microsoft Security','https://www.microsoft.com/en-us/security/blog/feed/'),('Cisco Talos','https://blog.talosintelligence.com/rss/'),('Unit 42','https://unit42.paloaltonetworks.com/feed/'),('IT-Connect','https://www.it-connect.fr/feed/'),('ZATAZ','https://www.zataz.com/feed/'),('Sophos','https://news.sophos.com/en-us/feed/')]: add(name,url)
# Recherches RSS par domaine : indexation non garantie, distinctes des flux officiels.
for topic,query,domains in [('Cyber','cybersécurité OR cybersecurity',['cisa.gov','nist.gov','darkreading.com','cloud.google.com','lemagit.fr','cert.europa.eu','cyber.gouv.fr']),('Russie-Ukraine','Ukraine Russie OR Russia Ukraine',['reuters.com','apnews.com','bbc.com','france24.com','rfi.fr','lemonde.fr','kyivindependent.com','pravda.com.ua','meduza.io','themoscowtimes.com','understandingwar.org','news.un.org']),('Police Paris','(police OR gendarmerie OR justice OR sécurité) (Paris OR Seine-Saint-Denis OR Hauts-de-Seine OR Val-de-Marne)',['prefecturedepolice.interieur.gouv.fr','interieur.gouv.fr','police-nationale.interieur.gouv.fr','leparisien.fr','bfmtv.com','france3-regions.franceinfo.fr','francebleu.fr','actu.fr','20minutes.fr','franceinfo.fr'])]:
 for domain in domains: add(domain+' (Google Actualités)','https://news.google.com/rss/search?'+urlencode({'q':query+' site:'+domain+' when:7d','hl':'fr','gl':'FR','ceid':'FR:fr'}),topic)
def clean(s): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s or ''))).strip()
def fetch(pair):
 name,url,topic=pair
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'CyberWatch RSS reader/3.0'})
  with urllib.request.urlopen(req,timeout=20) as r: parsed=feedparser.parse(r.read())
  if not parsed.version: raise ValueError('Flux non reconnu')
  out=[]
  for i in parsed.entries[:30]:
   title=clean(i.get('title')); desc=clean(i.get('summary')); link=i.get('link',''); stamp=i.get('published_parsed') or i.get('updated_parsed'); date=datetime(*stamp[:6],tzinfo=timezone.utc).isoformat() if stamp else ''
   if not title or not link.startswith(('https://','http://')): continue
   t=(title+' '+desc).lower()
   if topic=='Police Paris' and not re.search(r'paris|seine.saint.denis|hauts.de.seine|val.de.marne|île.de.france|ile.de.france',t): continue
   cat=topic if topic!='Cyber' else 'Vulnérabilités' if re.search(r'cve-|vulnerab|vulnérab|patch|correctif',t) else 'Ransomwares' if 'ransom' in t else 'Fuites de données' if re.search(r'breach|fuite|leak',t) else 'Menaces'
   out.append(dict(title=title,summary=desc[:650],url=link,date=date,source=name,category=cat,priority='Alerte officielle' if name=='CERT-FR Alertes' else 'À examiner'))
  return out
 except Exception as e: print(name,e); return None
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: results=list(ex.map(fetch,feeds))
 if all(r is None for r in results): raise SystemExit('Aucune source accessible')
 try: old=json.load(open('news.json'))
 except FileNotFoundError: old={'articles':[]}
 articles={a['url']:a for a in old['articles']}
 for r in results:
  for a in r or []: articles[a['url']]=a
 items=[]
 for cat in ['Vulnérabilités','Ransomwares','Fuites de données','Menaces','Russie-Ukraine','Police Paris']:
  items.extend(sorted((a for a in articles.values() if a['category']==cat),key=lambda a:a['date'],reverse=True)[:500])
 json.dump({'updated':datetime.now(timezone.utc).isoformat(),'articles':sorted(items,key=lambda a:a['date'],reverse=True),'sources_ok':sum(r is not None for r in results),'sources_total':len(feeds)},open('news.json','w'),ensure_ascii=False,indent=2)
