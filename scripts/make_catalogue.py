"""Writes site/data/catalogue.json: the hand-maintained part of the site
(exams, syllabus outlines, key dates, cut-offs, state directory).
Edit the tables below, then run:  python3 scripts/make_catalogue.py
Every date and cut-off carries the page it was taken from."""
import json, pathlib

C, S = "central", "state"
E = []
def exam(id, name, full, by, site, cat, who, stages, syllabus, match, q, state=None):
    E.append(dict(id=id, name=name, full=full, by=by, site=site, scope=S if state else C, state=state,
                  cat=cat, who=who, stages=stages.split(" > "),
                  syllabus=[dict(paper=p, topics=t) for p, t in syllabus], match=match, q=q))

GS = "Current affairs; history; geography; polity; economy; environment; general science"
APT = "Reasoning, data interpretation, basic numeracy, comprehension"
BANK_PRE = ("Prelims", "English language; quantitative aptitude or numerical ability; reasoning ability")

# ---- UPSC and defence
exam("upsc-cse","UPSC Civil Services","Civil Services Examination (IAS, IPS, IFS and allied services)","UPSC","https://upsc.gov.in","Civil services","Graduates, 21 to 32 years (general)",
 "Prelims > Mains > Personality test",
 [("Prelims GS I",GS+" (200 marks, counted)"),("Prelims CSAT",APT+" (200 marks, 33% to qualify)"),
  ("Mains qualifying","One Indian language and English, 300 marks each"),("Mains merit","Essay; GS I heritage, history, society, geography; GS II governance, constitution, international relations; GS III economy, technology, environment, security; GS IV ethics; one optional subject, two papers. 1,750 marks"),("Personality test","275 marks")],
 r"\bupsc\b.*\b(cse|civil serv|ias|prelims|mains|calendar)|\bcivil services \(?(exam|prelim|main)|\bias (prelims|mains)", "UPSC civil services exam")
exam("upsc-nda","NDA & NA","National Defence Academy and Naval Academy Examination","UPSC","https://upsc.gov.in","Defence","Class 12 pass or appearing, unmarried, 16½ to 19½ years",
 "Written exam > SSB interview > Medical",[("Mathematics","Algebra, matrices, trigonometry, geometry, calculus, vectors, statistics and probability (300 marks)"),("General Ability Test","English; physics, chemistry, general science, history, geography, current events (600 marks)")],
 r"\bnda\b(?!.*\b(bjp|modi|alliance|seat|mla|cm\b|bihar))|national defence academy", "UPSC NDA NA exam")
exam("upsc-cds","CDS","Combined Defence Services Examination","UPSC","https://upsc.gov.in","Defence","Graduates; engineering degree for the Naval Academy",
 "Written exam > SSB interview > Medical",[("English","Comprehension, grammar, vocabulary (100)"),("General knowledge","Current events, science, history, geography, polity (100)"),("Elementary mathematics","Arithmetic, algebra, trigonometry, geometry, mensuration, statistics (100; not for OTA)")],
 r"\bcds\b|combined defence services", "UPSC CDS exam")
exam("upsc-capf","CAPF AC","Central Armed Police Forces (Assistant Commandants)","UPSC","https://upsc.gov.in","Defence","Graduates, 20 to 25 years",
 "Written exam > Physical and medical > Interview",[("Paper I","General ability and intelligence: reasoning, science, current events, polity, economy, history, geography (250)"),("Paper II","Essay, precis and comprehension (200)")],
 r"\bcapf\b|central armed police forces \(ac", "UPSC CAPF assistant commandant exam")
exam("upsc-ese","ESE / IES","Engineering Services Examination","UPSC","https://upsc.gov.in","Engineering","Engineering graduates, 21 to 30 years",
 "Prelims > Mains > Personality test",[("Prelims","General studies and engineering aptitude; one engineering discipline"),("Mains","Two conventional papers in civil, mechanical, electrical, or electronics and telecommunication")],
 r"\bupsc ese\b|\bengineering services exam|\bies \d{4}", "UPSC engineering services exam")
exam("afcat","AFCAT","Air Force Common Admission Test","Indian Air Force","https://afcat.cdac.in","Defence","Graduates; age depends on branch",
 "Online test > AFSB interview > Medical",[("AFCAT","General awareness; verbal ability in English; numerical ability; reasoning and military aptitude")],
 r"\bafcat\b", "AFCAT exam")
exam("agniveer","Agniveer","Agnipath recruitment: Army, Navy, Air Force","Armed forces","https://www.joinindianarmy.nic.in","Defence","Class 8, 10 or 12 pass, depending on trade",
 "Online test > Physical test > Medical",[("Common entrance","General knowledge, general science, mathematics, reasoning; English and physics for technical and Air Force science entries")],
 r"\bagniveer|\bagnipath", "Agniveer recruitment result admit card")

# ---- SSC
SSC="https://ssc.gov.in"
exam("ssc-cgl","SSC CGL","Combined Graduate Level Examination","SSC",SSC,"SSC","Graduates, 18 to 32 years depending on post",
 "Tier I > Tier II > Document verification",[("Tier I (qualifying)","General intelligence and reasoning; general awareness; quantitative aptitude; English comprehension"),("Tier II Paper I","Mathematical abilities; reasoning; English; general awareness; computer knowledge; data entry speed test"),("Tier II Paper II","Statistics, for Junior Statistical Officer and Statistical Investigator posts")],
 r"^(?!.*\b(ossc|osssc|jssc|bssc|hssc|dsssb)\b).*(\bcgl\b|combined graduate level)", "SSC CGL")
exam("ssc-chsl","SSC CHSL","Combined Higher Secondary Level Examination","SSC",SSC,"SSC","Class 12 pass, 18 to 27 years",
 "Tier I > Tier II with skill test > Document verification",[("Tier I","English; general intelligence; quantitative aptitude; general awareness"),("Tier II","Mathematics and reasoning; English and general awareness; computer knowledge; typing or data entry test")],
 r"^(?!.*\b(ossc|osssc|jssc|bssc|hssc|dsssb)\b).*(\bchsl\b|combined higher secondary)", "SSC CHSL")
exam("ssc-mts","SSC MTS & Havaldar","Multi Tasking (Non-Technical) Staff and Havaldar","SSC",SSC,"SSC","Class 10 pass",
 "Computer-based exam > Physical test (Havaldar) > Document verification",[("Session I (qualifying)","Numerical ability; reasoning and problem solving"),("Session II","General awareness; English comprehension")],
 r"\bssc mts\b|\bssc\b.*multi.?tasking|\bmts\b.*\bhavaldar", "SSC MTS Havaldar")
exam("ssc-gd","SSC GD Constable","Constable (GD) in CAPFs, SSF and Assam Rifles","SSC",SSC,"Police","Class 10 pass, 18 to 23 years",
 "Computer-based exam > PET and PST > Medical",[("Computer-based exam","Reasoning; general knowledge and awareness; elementary mathematics; English or Hindi")],
 r"\bssc gd\b|\bgd constable", "SSC GD constable")
exam("ssc-cpo","SSC CPO","Sub-Inspector in Delhi Police and CAPFs","SSC",SSC,"Police","Graduates, 20 to 25 years",
 "Paper I > PET and PST > Paper II > Medical",[("Paper I","Reasoning; general knowledge; quantitative aptitude; English"),("Paper II","English language and comprehension")],
 r"\bssc cpo\b|\bcpo si\b", "SSC CPO sub inspector")
exam("ssc-je","SSC JE","Junior Engineer (Civil, Mechanical, Electrical)","SSC",SSC,"Engineering","Engineering diploma or degree",
 "Paper I > Paper II > Document verification",[("Paper I","Reasoning; general awareness; the chosen engineering branch"),("Paper II","The chosen engineering branch in depth")],
 r"\bssc je\b|\bssc\b.*junior engineer", "SSC JE junior engineer")

# ---- Railways
RRB="https://www.rrbcdg.gov.in"
exam("rrb-ntpc","RRB NTPC","Non-Technical Popular Categories (graduate and undergraduate)","Railway Recruitment Boards",RRB,"Railways","Class 12 pass or graduates, depending on post",
 "CBT 1 > CBT 2 > Typing or aptitude test > Document verification",[("CBT 1","General awareness 40; mathematics 30; reasoning 30. 100 questions in 90 minutes"),("CBT 2","General awareness 50; mathematics 35; reasoning 35. 120 questions in 90 minutes")],
 r"\bntpc\b.*\b(rrb|railway|cbt|exam|result|admit|answer)|\brrb\b.*\bntpc", "RRB NTPC")
exam("rrb-group-d","RRB Group D","Level 1 posts","Railway Recruitment Boards",RRB,"Railways","Class 10 pass or ITI",
 "CBT > Physical efficiency test > Document verification and medical",[("CBT","General science 25; mathematics 25; reasoning 30; general awareness and current affairs 20. 90 minutes")],
 r"\b(rrb|railway|rrc)\b.*\b(group d|level.?1)\b|\bgroup d\b.*\b(rrb|railway)", "RRB Group D")
exam("rrb-alp","RRB ALP","Assistant Loco Pilot","Railway Recruitment Boards",RRB,"Railways","Class 10 with ITI, or engineering diploma or degree",
 "CBT 1 > CBT 2 > Aptitude test > Document verification",[("CBT 1","Mathematics; reasoning; general science; general awareness"),("CBT 2 Part A","Mathematics; reasoning; basic science and engineering"),("CBT 2 Part B","Trade syllabus, qualifying")],
 r"\b(rrb|railway)\b.*\b(alp|loco pilot)\b", "RRB ALP assistant loco pilot")
exam("rrb-je","RRB JE","Junior Engineer","Railway Recruitment Boards",RRB,"Railways","Engineering diploma or degree",
 "CBT 1 > CBT 2 > Document verification",[("CBT 1","Mathematics; reasoning; general awareness; general science"),("CBT 2","General awareness; physics and chemistry; computers; environment; technical abilities")],
 r"\b(rrb|railway)\b.*\b(je|junior engineer)\b", "RRB JE junior engineer")

# ---- Banking and insurance
IB="https://www.ibps.in"
exam("ibps-po","IBPS PO","Probationary Officers / Management Trainees","IBPS",IB,"Banking","Graduates, 20 to 30 years",
 "Prelims > Mains > Interview",[BANK_PRE,("Mains","Reasoning and computer aptitude; general, economy and banking awareness; English; data analysis; descriptive writing")],
 r"\bibps po\b|\bibps\b.*\b(po/mt|probationary officer)", "IBPS PO")
exam("ibps-clerk","IBPS Clerk","Customer Service Associates","IBPS",IB,"Banking","Graduates, 20 to 28 years",
 "Prelims > Mains > Language test",[BANK_PRE,("Mains","General and financial awareness; English; reasoning; quantitative aptitude")],
 r"\bibps (clerk|csa)\b|\bibps\b.*customer service associate", "IBPS Clerk")
exam("ibps-rrb","IBPS RRB","Regional Rural Bank Officers and Office Assistants","IBPS",IB,"Banking","Graduates; age depends on scale",
 "Prelims > Mains > Interview (officers)",[("Prelims","Reasoning; numerical ability or quantitative aptitude"),("Mains","Reasoning; computer knowledge; general awareness; English or Hindi; quantitative aptitude")],
 r"\bibps rrb\b|\bibps\b.*regional rural bank", "IBPS RRB")
SB="https://sbi.bank.in/web/careers"
exam("sbi-po","SBI PO","Probationary Officers","State Bank of India",SB,"Banking","Graduates, 21 to 30 years",
 "Prelims > Mains > Psychometric test, group exercise, interview",[BANK_PRE,("Mains","Reasoning and computer aptitude; data analysis; general, economy and banking awareness; English; descriptive test")],
 r"\bsbi po\b", "SBI PO")
exam("sbi-clerk","SBI Clerk","Junior Associates (Customer Support and Sales)","State Bank of India",SB,"Banking","Graduates, 20 to 28 years",
 "Prelims > Mains > Language test",[BANK_PRE,("Mains","General and financial awareness; English; quantitative aptitude; reasoning and computer aptitude")],
 r"\bsbi (clerk|junior associate|ja)\b", "SBI Clerk")
exam("rbi-grade-b","RBI Grade A & B","Officers in Grade A and Grade B","Reserve Bank of India","https://opportunities.rbi.org.in","Banking","Graduates with the notified marks, 21 to 30 years",
 "Phase I > Phase II > Interview",[("Phase I","General awareness; English; quantitative aptitude; reasoning"),("Phase II (Grade B General)","Economic and social issues; English writing; finance and management. Grade A papers depend on the stream")],
 r"\brbi grade.?[ab]\b", "RBI Grade A Grade B officer")
exam("rbi-assistant","RBI Assistant","Assistant","Reserve Bank of India","https://opportunities.rbi.org.in","Banking","Graduates, 20 to 28 years",
 "Prelims > Mains > Language test",[BANK_PRE,("Mains","Reasoning; English; numerical ability; general awareness; computer knowledge")],
 r"\brbi assistant\b", "RBI Assistant exam")
exam("lic-aao","LIC AAO","Assistant Administrative Officer","Life Insurance Corporation","https://licindia.in","Banking","Graduates, 21 to 30 years",
 "Prelims > Mains > Interview",[("Prelims","Reasoning; quantitative aptitude; English (qualifying)"),("Mains","Reasoning; general knowledge; professional knowledge; insurance awareness; descriptive English")],
 r"\blic (aao|ado|hfl)\b", "LIC AAO exam")

# ---- Admissions
exam("jee-main","JEE Main","Joint Entrance Examination (Main)","NTA","https://jeemain.nta.nic.in","Engineering","Class 12 with physics, chemistry and mathematics",
 "Session 1 > Session 2 > JoSAA or CSAB counselling",[("Mathematics","Sets, complex numbers, matrices, calculus, coordinate geometry, vectors, probability"),("Physics","Mechanics, thermodynamics, electrodynamics, optics, modern physics, experimental skills"),("Chemistry","Physical, inorganic and organic chemistry"),("Pattern","75 questions, 300 marks, 3 hours; one mark deducted for a wrong answer")],
 r"\bjee.?main", "JEE Main")
exam("jee-advanced","JEE Advanced","Entrance to the IITs","IITs","https://jeeadv.ac.in","Engineering","Top candidates of JEE Main",
 "JEE Main > Paper 1 and Paper 2 > JoSAA counselling",[("Both papers","Physics, chemistry and mathematics. Both papers are compulsory, 3 hours each")],
 r"\bjee.?adv", "JEE Advanced")
exam("gate","GATE","Graduate Aptitude Test in Engineering","IISc and IITs","https://gate2027.iitm.ac.in","Engineering","Third year or higher of a degree in engineering, science, commerce or arts",
 "Single computer-based test > Score card > COAP, CCMT or PSU selection",[("General aptitude","Verbal, quantitative, analytical and spatial aptitude (15 marks)"),("Subject paper","Chosen from about 30 papers, with engineering mathematics where listed (85 marks)")],
 r"\bgate (20\d\d|exam|result|admit|score|answer|registration|cut)", "GATE 2027 exam IIT")
exam("neet-ug","NEET UG","National Eligibility cum Entrance Test (UG)","NTA","https://neet.nta.nic.in","Medical","Class 12 with physics, chemistry and biology, 17 years or older",
 "Single test > MCC and state counselling",[("Physics","Mechanics, thermodynamics, electrodynamics, optics, modern physics"),("Chemistry","Physical, inorganic and organic chemistry"),("Biology","Diversity, structure, physiology, genetics and evolution, ecology, biotechnology"),("Marks","720 marks: physics 180, chemistry 180, biology 360")],
 r"\bneet\b(?!.?(pg|mds|ss)\b)", "NEET UG")
exam("neet-pg","NEET PG","Entrance to MD, MS and PG diploma courses","NBEMS","https://natboard.edu.in","Medical","MBBS with completed internship",
 "Single test > MCC and state counselling",[("Paper","Pre-clinical, para-clinical and clinical subjects of the MBBS curriculum")],
 r"\bneet.?pg\b", "NEET PG")
exam("cuet-ug","CUET UG","Common University Entrance Test (UG)","NTA","https://cuet.nta.nic.in","University","Class 12 pass or appearing",
 "Computer-based test > Score card > University counselling",[("Languages","Reading comprehension, literary aptitude, vocabulary"),("Domain subjects","Class 12 NCERT syllabus of the chosen subjects"),("General aptitude test","General knowledge, current affairs, numerical ability, reasoning")],
 r"\bcuet\b(?!.?\(?pg)", "CUET UG")
exam("cuet-pg","CUET PG","Common University Entrance Test (PG)","NTA","https://exams.nta.nic.in/cuet-pg","University","Graduates or final-year students",
 "Computer-based test > Score card > University counselling",[("Paper","Questions from the chosen subject, as listed in the NTA syllabus for each paper code")],
 r"\bcuet.?\(?pg", "CUET PG")
exam("ugc-net","UGC NET","National Eligibility Test: JRF, Assistant Professor, PhD admission","NTA","https://ugcnet.nta.nic.in","Teaching","Postgraduates; four-year degree holders as notified",
 "Paper 1 and Paper 2 in one sitting > Score card and e-certificate",[("Paper 1","Teaching and research aptitude, comprehension, reasoning, data interpretation, ICT, environment, higher education (100)"),("Paper 2","The chosen subject (200)")],
 r"\bugc.?net\b", "UGC NET")
exam("csir-net","CSIR NET","Joint CSIR-UGC NET for science subjects","NTA","https://csirnet.nta.nic.in","Teaching","MSc or equivalent",
 "Single computer-based test > Score card",[("Part A","General aptitude"),("Parts B and C","Chemical, earth, life, mathematical or physical sciences")],
 r"\bcsir.?(ugc.?)?net\b", "CSIR NET")
exam("ctet","CTET","Central Teacher Eligibility Test","CBSE","https://ctet.nic.in","Teaching","DElEd or BEd as notified",
 "Paper I (Classes 1 to 5) > Paper II (Classes 6 to 8) > Certificate",[("Paper I","Child development and pedagogy; language I and II; mathematics; environmental studies"),("Paper II","Child development and pedagogy; language I and II; mathematics and science, or social studies"),("Marks","150 per paper, no negative marking")],
 r"\bctet\b", "CTET")
exam("cat","CAT","Common Admission Test for IIMs and other B-schools","IIMs","https://iimcat.ac.in","Management","Graduates or final-year students",
 "Computer-based test > Score card > Written ability test and interview",[("VARC","Reading comprehension and verbal ability"),("DILR","Data interpretation and logical reasoning"),("QA","Arithmetic, algebra, geometry, number system, modern maths")],
 r"\bcat (20\d\d|exam|result|score|percentile|answer)|\biim cat\b", "CAT 2026 IIM exam result")
exam("clat","CLAT","Common Law Admission Test","Consortium of NLUs","https://consortiumofnlus.ac.in","Law","Class 12 for UG; LLB for PG",
 "Single test > Score card > NLU counselling",[("CLAT UG","English; current affairs and general knowledge; legal reasoning; logical reasoning; quantitative techniques"),("CLAT PG","Constitutional law and other LLB subjects")],
 r"\bclat\b", "CLAT exam NLU")

# ---- States
def psc(id,name,full,by,site,state,match,q,syl=None,stages="Prelims > Mains > Interview"):
    exam(id,name,full,by,site,"Civil services","Graduates; age limits and local eligibility set by the state",stages,
      syl or [("Prelims",GS+", with "+state+" topics; an aptitude paper where notified"),("Mains","Descriptive papers in languages, essay and general studies, with "+state+" history, geography and administration")],match,q,state)
psc("uppsc-pcs","UPPSC PCS","Combined State / Upper Subordinate Services","UPPSC","https://uppsc.up.nic.in","Uttar Pradesh",r"\buppsc\b","UPPSC PCS",
 [("Prelims GS I","General studies (200 marks, counted)"),("Prelims CSAT",APT+"; Hindi and English (33% to qualify)"),("Mains","General Hindi; essay; general studies I to VI, of which V and VI cover Uttar Pradesh. Optional subjects have been dropped")])
psc("bpsc-cce","BPSC CCE","Integrated Combined Competitive Examination","BPSC","https://bpsc.bihar.gov.in","Bihar",r"\bbpsc\b","BPSC",
 [("Prelims","General studies, 150 questions, with Bihar history, geography and economy"),("Mains","General Hindi (qualifying); general studies I and II; essay; optional paper (qualifying)")])
psc("mpsc-rajyaseva","MPSC Rajyaseva","Maharashtra Civil Services Combined Examination","MPSC","https://mpsc.gov.in","Maharashtra",r"\bmpsc\b(?!.*\b(meghalaya|mizoram|manipur))","MPSC exam",
 [("Prelims",GS+"; CSAT (qualifying)"),("Mains","Descriptive: Marathi and English (qualifying), essay, general studies. MPSC has announced changes from 2027, including removal of the optional subject; read the current scheme")])
psc("rpsc-ras","RPSC RAS","Rajasthan State and Subordinate Services","RPSC","https://rpsc.rajasthan.gov.in","Rajasthan",r"\brpsc\b","RPSC RAS",
 [("Prelims","General knowledge and general science, 200 marks, with Rajasthan history, culture, geography, polity and economy"),("Mains","General studies I to III; general Hindi and general English. 200 marks each")])
psc("mppsc-sse","MPPSC State Service","State Service Examination","MPPSC","https://mppsc.mp.gov.in","Madhya Pradesh",r"\bmppsc\b","MPPSC")
psc("tnpsc-group-1","TNPSC Group 1","Combined Civil Services Examination I","TNPSC","https://tnpsc.gov.in","Tamil Nadu",r"\btnpsc\b(?!.*group.?(2|4|ii|iv))","TNPSC Group 1")
psc("tnpsc-group-2","TNPSC Group 2 & 2A","Combined Civil Services Examination II","TNPSC","https://tnpsc.gov.in","Tamil Nadu",r"\btnpsc\b.*group.?(2|ii\b)","TNPSC Group 2",
 [("Prelims","General studies; aptitude and mental ability; general Tamil or general English"),("Mains","Tamil eligibility test; general studies, with Tamil Nadu heritage and administration")],"Prelims > Mains > Counselling")
psc("tnpsc-group-4","TNPSC Group 4","Combined Civil Services Examination IV (incl. VAO)","TNPSC","https://tnpsc.gov.in","Tamil Nadu",r"\btnpsc\b.*group.?(4|iv\b)","TNPSC Group 4",
 [("Single paper","Tamil eligibility and scoring test; general studies; aptitude and mental ability. Class 10 standard")],"Single written exam > Certificate verification > Counselling")
psc("appsc-group-1","APPSC Groups","Group 1 and Group 2 Services","APPSC","https://psc.ap.gov.in","Andhra Pradesh",r"\bappsc\b(?!.*arunachal)","APPSC Group 1 Group 2")
psc("tgpsc-group-1","TGPSC Groups","Group 1, 2 and 3 Services","TGPSC","https://www.tgpsc.gov.in","Telangana",r"\bt[gs]psc\b","TGPSC Group 1 Group 2")
psc("kpsc-kas","KPSC KAS","Gazetted Probationers (Group A and B)","KPSC","https://kpsc.kar.nic.in","Karnataka",r"\bkpsc\b(?!.*kerala)","KPSC KAS Karnataka")
psc("kerala-psc","Kerala PSC","KAS, LDC, LGS and other examinations","Kerala PSC","https://www.keralapsc.gov.in","Kerala",r"\bkerala psc\b","Kerala PSC exam",
 [("Common preliminary","General knowledge, Kerala renaissance and geography, current affairs, basic mathematics, mental ability"),("Main stage","Set by post; Malayalam or Kannada/Tamil and English are included for most ministerial posts")],"Preliminary > Main exam > Rank list > Advice")
psc("opsc-ocs","OPSC OCS","Odisha Civil Services Examination","OPSC","https://www.opsc.gov.in","Odisha",r"\bopsc\b","OPSC OCS Odisha")
psc("wbpsc-wbcs","WBCS","West Bengal Civil Service (Executive) etc.","WBPSC","https://psc.wb.gov.in","West Bengal",r"\bwbcs\b|\bwbpsc\b","WBPSC WBCS")
psc("gpsc-class-1-2","GPSC Class 1 & 2","Gujarat Administrative and Civil Services","GPSC","https://gpsc.gujarat.gov.in","Gujarat",r"\bgpsc\b(?!.*goa)","GPSC Gujarat class 1 2")
psc("hpsc-hcs","HPSC HCS","Haryana Civil Services and Allied Services","HPSC","https://hpsc.gov.in","Haryana",r"\bhpsc\b","HPSC HCS Haryana")
psc("ppsc-pcs","PPSC PCS","Punjab State Civil Services Combined Exam","PPSC","https://ppsc.gov.in","Punjab",r"\bppsc\b(?!.*(pakistan|lahore))","PPSC PCS Punjab")
psc("jpsc-cce","JPSC Civil Services","Combined Civil Services Examination","JPSC","https://www.jpsc.gov.in","Jharkhand",r"\bjpsc\b","JPSC civil services Jharkhand")
psc("cgpsc-sse","CGPSC State Service","State Service Examination","CGPSC","https://psc.cg.gov.in","Chhattisgarh",r"\bcgpsc\b","CGPSC")
psc("ukpsc-pcs","UKPSC PCS","Combined State Civil / Upper Subordinate Services","UKPSC","https://psc.uk.gov.in","Uttarakhand",r"\bukpsc\b","UKPSC PCS")
psc("apsc-cce","APSC CCE","Combined Competitive Examination","APSC","https://apsc.nic.in","Assam",r"\bapsc\b","APSC CCE Assam")
psc("hppsc-has","HPPSC HAS","Himachal Pradesh Administrative Services","HPPSC","https://www.hppsc.hp.gov.in","Himachal Pradesh",r"\bhppsc\b|\bhpas\b","HPPSC HPAS")
psc("jkpsc-cce","JKPSC KAS","Combined Competitive Examination","JKPSC","https://jkpsc.nic.in","Jammu and Kashmir",r"\bjkpsc\b","JKPSC")
def police(id,name,by,site,state,match,q):
    exam(id,name,"Constable and Sub-Inspector recruitment",by,site,"Police","Class 12 for constable, graduates for SI, unless notified otherwise",
     "Written exam > Physical test > Document verification > Medical",[("Written exam","General knowledge and current affairs, reasoning, numerical ability, general language; state topics as notified")],match,q,state)
police("up-police","UP Police","UPPRPB","https://uppbpb.gov.in","Uttar Pradesh",r"\bup police\b.*\b(constable|si|recruit|exam|result|admit|answer|cut)","UP Police constable SI recruitment exam")
police("bihar-police","Bihar Police","CSBC and BPSSC","https://csbc.bihar.gov.in","Bihar",r"\bbihar police\b.*\b(constable|si|recruit|exam|result|admit|answer|cut)|\bcsbc\b|\bbpssc\b","Bihar Police constable SI CSBC exam")
police("rajasthan-police","Rajasthan Police","Rajasthan Police and RPSC","https://police.rajasthan.gov.in","Rajasthan",r"\brajasthan police\b.*\b(constable|si|recruit|exam|result|admit|answer|cut)","Rajasthan Police constable")

# ---- Key dates: (exam, what, start, end, certainty, source)
D = [
 ("upsc-nda","Last day to apply, NDA & NA (I) 2027, 6 pm","2026-12-22",None,"announced","https://www.upsc.gov.in/latest-updates/examinations/22909/"),
 ("upsc-cds","Last day to apply, CDS (I) 2027, 6 pm","2026-12-22",None,"announced","https://www.upsc.gov.in/latest-updates/examinations/22911/"),
 ("ssc-chsl","CHSL 2026 Tier I","2026-12-03","2026-12-31","announced","https://exampilot.ai/guides/ssc-chsl-exam-date"),
 ("rrb-ntpc","Graduate CBT 1 begins (CEN 06/2026)","2026-12-23",None,"announced","https://news.google.com/rss/articles/CBMilAFBVV95cUxNNkRBUE5rUm1MSFlqdzNzTFFSa21GNmp3ZmsxdDI1SHp0SnRVN3RoR3dqQXN0OUdHQWJyX08xQ19NRmh6dzBmZ3BnQ1g5amRvOHpsb2IxWHo2YWd2MDBCWnNwUC1qZXZmZjI3QkJJcERSU0d5LTFWT2ZhYWx2dC0yT3MwMkV3NmYyQVpaYWgtRUtlQkVU?oc=5"),
 ("ibps-clerk","Clerk 2026 mains","2026-12-27",None,"announced","https://examatlas.com/blogs/ibps-clerk-result"),
 ("ukpsc-pcs","Lower PCS prelims 2026","2026-12-27",None,"announced","https://samvegias.com/ukpsc-exam-calendar/"),
 ("upsc-cse","CSE 2027 notification","2027-01-13",None,"announced","https://answerwriting.com/upsc-calendar-2027"),
 ("bpsc-cce","72nd CCE prelims (rescheduled)","2027-01-17",None,"announced","https://bpsc.guru/bpsc-cut-off/"),
 ("jee-main","JEE Main 2027 Session 1","2027-01-20","2027-01-28","announced","https://mycollegepath.in/nta-exam-calendar-2027-jee-main-date-announced.html"),
 ("mppsc-sse","State Service prelims 2027","2027-01-24",None,"announced","https://gsmitra.in/mppsc-exam-calendar-2027/"),
 ("afcat","AFCAT 1/2027","2027-01-31",None,"announced","https://cadetsdefenceacademy.com/afcat-1-2027-notification/"),
 ("upsc-cse","CSE 2027 last day to apply","2027-02-02",None,"announced","https://answerwriting.com/upsc-calendar-2027"),
 ("gate","GATE 2027 (6, 7, 13, 14, 20, 21 Feb)","2027-02-06","2027-02-21","announced","https://www.shiksha.com/engineering/gate-exam"),
 ("cuet-pg","CUET PG 2027 window","2027-03-01","2027-03-25","announced","https://www.sarvgyan.com/nta-exam-calendar"),
 ("gate","GATE 2027 result","2027-03-19",None,"tentative","https://formsarthi.com/blog/gate-2027-exam-date-admit-card-city-allotment-4-january-exams-from-6-february"),
 ("jee-main","JEE Main 2027 Session 2","2027-04-02","2027-04-07","announced","https://mycollegepath.in/nta-exam-calendar-2027-jee-main-date-announced.html"),
 ("upsc-nda","NDA & NA (I) 2027 written exam","2027-04-11",None,"announced","https://www.upsc.gov.in/latest-updates/examinations/22909/"),
 ("upsc-cds","CDS (I) 2027 written exam","2027-04-11",None,"announced","https://www.upsc.gov.in/latest-updates/examinations/22911/"),
 ("rpsc-ras","RAS mains 2026","2027-05-01","2027-05-02","tentative","https://www.careerpower.in/rpsc-ras-result.html"),
 ("mppsc-sse","State Service mains 2027","2027-05-10","2027-05-15","announced","https://gsmitra.in/mppsc-exam-calendar-2027/"),
 ("upsc-cse","CSE 2027 prelims","2027-05-23",None,"announced","https://answerwriting.com/upsc-calendar-2027"),
 ("upsc-cse","CSE 2027 mains begin","2027-08-20",None,"announced","https://answerwriting.com/upsc-calendar-2027"),
 ("tnpsc-group-1","Group 1 prelims 2027","2027-10-03",None,"tentative","https://testbook.com/news/tnpsc-annual-planner-2027-out/"),
 ("tnpsc-group-4","Group 4 exam 2027","2027-12-11",None,"tentative","https://testbook.com/news/tnpsc-annual-planner-2027-out/"),
 ("tnpsc-group-2","Group 2 & 2A prelims","2028-01-08",None,"tentative","https://testbook.com/news/tnpsc-annual-planner-2027-out/"),
]
dates=[dict(exam=a,what=b,start=c,end=d,certainty=e,source=f) for a,b,c,d,e,f in D]

# ---- Cut-offs: (exam, year, stage, unit, UR, EWS, OBC, SC, ST, note, source). None = not found, never guessed.
clear="https://www.clearias.com/upsc-cse-2025-cut-off-marks/"
jm="https://news.careers360.com/jee-main-2026-cut-offs-for-all-categories-qualify-for-jee-advanced-year"
jms="https://www.shiksha.com/b-tech/jee-main-exam-cutoff"
K = [
 ("upsc-cse","2025","Prelims GS I","out of 200",92.66,89.34,92.00,84.00,82.66,"",clear),
 ("upsc-cse","2025","Mains","out of 1,750",739,706,717,700,694,"",clear),
 ("upsc-cse","2025","Final","out of 2,025",963,926,931,905,902,"",clear),
 ("upsc-cse","2024","Final","out of 2,025",947,917,910,None,None,"","https://www.studyiq.com/articles/upsc-cut-off-2024"),
 ("jee-main","2026","Eligible for JEE Advanced","percentile",93.4123549,82.4164528,80.9232583,63.9172792,52.0174712,"OBC is OBC-NCL",jm),
 ("jee-main","2025","Eligible for JEE Advanced","percentile",93.1023262,80.3830119,79.4313582,61.1526933,47.9026465,"OBC is OBC-NCL",jms),
 ("jee-main","2024","Eligible for JEE Advanced","percentile",93.2362181,81.3266412,79.6757881,60.0923182,46.6975840,"OBC is OBC-NCL",jms),
 ("neet-ug","2026","Qualifying marks","out of 720",213,213,177,177,177,"Minimum to qualify; admission cut-offs are far higher","https://collegedunia.com/exams/neet/cutoff"),
 ("ssc-cgl","2025","Tier II Section I","minimum marks",54,45,45,36,36,"Minimum to qualify, not the post-wise selection cut-off","https://testbook.com/news/ssc-cgl-final-result-2025-26-out/"),
 ("ssc-cgl","2025","Tier II Section II","minimum marks",63,52.5,52.5,42,42,"Minimum to qualify, not the post-wise selection cut-off","https://testbook.com/news/ssc-cgl-final-result-2025-26-out/"),
 ("ibps-po","2025","Mains","out of 225",75.75,None,None,59.00,None,"","https://www.pw.live/banking/exams/ibps-po-cut-off"),
 ("ibps-po","2025","Final","out of 100",46.11,43.64,44.04,38.53,36.73,"One source only; check your IBPS score card page","https://www.mahendras.org/blogs/ibps-po-cut-off"),
 ("bpsc-cce","70th CCE","Mains","out of 900",445,428,None,None,403,"EBC 420","https://www.drishtiias.com/blog/bpsc-70th-cce-final-result-2026-pdf-cutoff"),
 ("bpsc-cce","70th CCE","Final","out of 1,020",528,528,528,493,508,"OBC column is Bihar's BC category; EBC 523","https://www.drishtiias.com/blog/bpsc-70th-cce-final-result-2026-pdf-cutoff"),
 ("rpsc-ras","2026","Prelims","out of 200",70.69,None,None,60.85,63.53,"Non-scheduled area, general posts","https://testbook.com/news/rpsc-ras-cut-off-2026-out/"),
]
cutoffs=[dict(exam=a,year=b,stage=c,unit=d,UR=e,EWS=f,OBC=g,SC=h,ST=i,note=j,source=k) for a,b,c,d,e,f,g,h,i,j,k in K]

# ---- State and UT directory: official portals
R = """Andhra Pradesh|APPSC https://psc.ap.gov.in|Police SLPRB https://slprb.ap.gov.in
Arunachal Pradesh|APPSC https://appsc.gov.in|APSSB https://apssb.nic.in
Assam|APSC https://apsc.nic.in|Police SLPRB https://slprbassam.in
Bihar|BPSC https://bpsc.bihar.gov.in|BSSC https://bssc.bihar.gov.in|Police CSBC https://csbc.bihar.gov.in|Police BPSSC https://bpssc.bihar.gov.in
Chhattisgarh|CGPSC https://psc.cg.gov.in|Vyapam https://vyapamcg.cgstate.gov.in
Goa|Goa PSC https://gpsc.goa.gov.in|GSSC https://gssc.goa.gov.in
Gujarat|GPSC https://gpsc.gujarat.gov.in|GSSSB https://gsssb.gujarat.gov.in
Haryana|HPSC https://hpsc.gov.in|HSSC https://hssc.gov.in
Himachal Pradesh|HPPSC https://www.hppsc.hp.gov.in|HPRCA https://hprca.hp.gov.in
Jharkhand|JPSC https://www.jpsc.gov.in|JSSC https://jssc.jharkhand.gov.in
Karnataka|KPSC https://kpsc.kar.nic.in|KEA https://cetonline.karnataka.gov.in/kea|Police https://ksp-recruitment.in
Kerala|Kerala PSC https://www.keralapsc.gov.in|CEE (KEAM) https://cee.kerala.gov.in
Madhya Pradesh|MPPSC https://mppsc.mp.gov.in|MPESB https://esb.mp.gov.in
Maharashtra|MPSC https://mpsc.gov.in|CET Cell https://cetcell.mahacet.org
Manipur|MPSC https://mpscmanipur.gov.in
Meghalaya|MPSC https://mpsc.nic.in
Mizoram|MPSC https://mpsc.mizoram.gov.in
Nagaland|NPSC https://npsc.nagaland.gov.in
Odisha|OPSC https://www.opsc.gov.in|OSSC https://www.ossc.gov.in|OSSSC https://www.osssc.gov.in
Punjab|PPSC https://ppsc.gov.in|PSSSB https://sssb.punjab.gov.in
Rajasthan|RPSC https://rpsc.rajasthan.gov.in|RSSB https://rssb.rajasthan.gov.in
Sikkim|SPSC https://spsc.sikkim.gov.in
Tamil Nadu|TNPSC https://tnpsc.gov.in|TNUSRB https://tnusrb.tn.gov.in|TRB https://trb.tn.gov.in
Telangana|TGPSC https://www.tgpsc.gov.in|Police TGLPRB https://www.tgprb.in
Tripura|TPSC https://tpsc.tripura.gov.in|JRBT https://jrbtripura.com
Uttar Pradesh|UPPSC https://uppsc.up.nic.in|UPSSSC https://upsssc.gov.in|Police UPPRPB https://uppbpb.gov.in
Uttarakhand|UKPSC https://psc.uk.gov.in|UKSSSC https://sssc.uk.gov.in
West Bengal|WBPSC https://psc.wb.gov.in|Police WBPRB https://prb.wb.gov.in|WBJEEB https://wbjeeb.nic.in
Andaman and Nicobar (UT)|Administration https://www.andaman.gov.in
Chandigarh (UT)|Administration https://chandigarh.gov.in
Dadra & Nagar Haveli and Daman & Diu (UT)|Administration https://ddd.gov.in
Delhi (UT)|DSSSB https://dsssb.delhi.gov.in|Delhi Police https://delhipolice.gov.in
Jammu and Kashmir (UT)|JKPSC https://jkpsc.nic.in|JKSSB https://jkssb.nic.in
Ladakh (UT)|Administration https://ladakh.gov.in
Lakshadweep (UT)|Administration https://lakshadweep.gov.in
Puducherry (UT)|Recruitment portal https://recruitment.py.gov.in"""
states=[]
for line in R.splitlines():
    n,*b=line.split("|"); states.append(dict(name=n,bodies=[dict(zip(("name","url"),x.rsplit(" ",1))) for x in b]))

ids={e["id"] for e in E}; assert len(ids)==len(E)
assert all(x["exam"] in ids for x in dates+cutoffs); assert len(states)==36
out=pathlib.Path(__file__).parent.parent/"site/data/catalogue.json"
out.write_text(json.dumps(dict(reviewed="2026-12-22",exams=E,dates=dates,cutoffs=cutoffs,states=states),ensure_ascii=False,indent=1))
print(len(E),"exams",len(dates),"dates",len(cutoffs),"cut-offs",len(states),"states/UTs")
