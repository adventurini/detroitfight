from chrome import *
P=[]
SEAN='Head Coach and owner Sean Goolsby'
L=lambda u,t:f'<a href="{u}">{t}</a>'
CALL='call <a href="tel:4076966969">407-696-6969</a> or text <a href="sms:3213862182">321-386-2182</a>'

# ---------------------------------------------------------------- HOME
P.append(dict(path='/',title='Jiu-Jitsu (BJJ) in Winter Springs, FL | Detroit Fight Company',
desc='Brazilian Jiu-Jitsu in Winter Springs, FL, led by an IBJJF Black Belt. Gi, No Gi and kids classes six days a week on Tuskawilla Road. First class free.',
h1='Brazilian Jiu-Jitsu (BJJ) in Winter Springs, FL',
lead='Detroit Fight Company is a BJJ academy on Tuskawilla Road, about two miles from Oviedo Mall. Adults train before work, at lunch and at night. Kids train after school. Your first class is free.',
photo=('jiu-jitsu-class-winter-springs','Sean Goolsby explaining a grip to two students on the Jiu-Jitsu mat in Winter Springs'),
board=board(),
service=('Brazilian Jiu-Jitsu classes','Gi, No Gi and kids Brazilian Jiu-Jitsu classes in Winter Springs, Florida, six days a week.'),
body=
sec('What a BJJ class is like',
'<p>Class starts with movement: hips, rolls, getting up off the floor without giving your back away. Then the coach teaches one technique and takes it apart, so you know where your hands go and why.</p>'
'<p>You repeat it with a partner. The partner adds a little resistance, then more. By the end you are in live rounds, trying to use it on somebody who has other plans.</p>'
f'<p>Those live rounds are the heart of Brazilian Jiu-Jitsu. Everybody spars here, new people included, and the coach decides who works with whom. You learn quickly what holds up, and you learn to breathe while it happens. {L("/adult-jiu-jitsu","How the adult program works")}.</p>')
+sec('Gi and No Gi Jiu-Jitsu, every week',
'<div class="duo"><div><h3>Gi</h3><p>You wear the jacket and pants, and so does your partner. Collars and sleeves become handles, so the match slows down and small details win it. '+L('/gi-jiu-jitsu','Gi Jiu-Jitsu')+'.</p></div>'
'<div><h3>No Gi</h3><p>Rash guard and shorts. Nothing to grab but the person, so it moves fast, and leg locks matter more. '+L('/no-gi-jiu-jitsu','No Gi Jiu-Jitsu')+'.</p></div></div>'
f'<p style="margin-top:22px">One membership covers both, so you never have to choose. If you want a starting point anyway, read {L("/gi-or-no-gi","Gi or No Gi for beginners")}.</p>')
+sec('A black belt who still competes',
pic('sean-goolsby-ibjjf','Sean Goolsby between matches at an IBJJF tournament','(min-width: 900px) 60vw, 100vw')+
f'<p style="margin-top:22px">{SEAN} is from Detroit, and he learned Jiu-Jitsu in Brazil. He started in Manaus, then spent close to seven years in São Paulo training with Claudio Calasans, who awarded his brown and black belts. In 2026 he won the Pan American Championship in his division and took silver at the No Gi Pan.</p>'
f'<p>The program carries that lineage by name: Calasans Brazilian Jiu-Jitsu, an official affiliate of Esporte Dez / Instituto Calasans Camargo.</p>'
f'<p>Second degree black belt Xavier Torres, black belt Paulo Games and brown belt Hana Radi coach here too. {L("/coaches","Meet the coaches")} or check {L("/competition-results","every result and its source")}.</p>',tint=True)
+sec('Kids Jiu-Jitsu in Winter Springs',
'<div class="duo"><div>'+pic('kids-jiu-jitsu-coach-sean','Sean Goolsby holding a laughing young student upside down on the mat','(min-width: 900px) 30vw, 100vw')+'</div><div>'
'<p>For ages 5 and up, Monday to Friday at 5:15 PM and Saturday at 10:00 AM. Kids learn to hold a position, get out from under someone bigger and keep their head when it gets hard. Nobody throws a punch.</p>'
f'<p>On weeknights the adult class starts fifteen minutes after the kids finish, so a parent can stay and train. {L("/kids-jiu-jitsu","Kids Jiu-Jitsu in Winter Springs")}.</p></div></div>')
+sec('Your first Jiu-Jitsu class',
'<ol class="steps"><li><div><b>Pick a time.</b> '+L('/free-class','Book online')+' and we confirm by text.</div></li>'
'<li><div><b>Show up ten minutes early.</b> Wear a fitted shirt and shorts with no pockets. Bring water and a towel. We lend you the rest.</div></li>'
'<li><div><b>Tell us it is your first day.</b> The coach introduces you, picks your partners and keeps an eye on you.</div></li></ol>'
f'<p>There is nothing to buy and nothing to sign up for before you try it. {L("/first-class","The full first day guide")}.</p>')
+sec('The academy on Tuskawilla Road',
'<p>We are at 1425 Tuskawilla Rd #209, in the Promenade at Tuskawilla. You can park for free right outside the door. Inside: a dedicated mat room with padded walls, changing rooms and showers, so a 6:00 AM or lunch class fits around a work day.</p>'
f'<p>Members drive in from Oviedo, Casselberry and Winter Park. {L("/find-us","Distances and the best road from each town")}.</p>'
+'<figure class="shot">'+pic('jiu-jitsu-mat-room','The Jiu-Jitsu mat room: black mats with a pale green edge, padded walls and the cage wall','(min-width: 900px) 60vw, 100vw')+'<figcaption>The mat room</figcaption></figure>',tint=True)
+sec('Also under this roof: Muay Thai',
f'<p>Head Muay Thai Coach Paulo Games, a professional fighter, teaches Monday, Tuesday and Wednesday at 8:00 PM. That is right after evening Jiu-Jitsu, on the same membership. {L("/muay-thai","Muay Thai in Winter Springs")}.</p>')
+reviews(['If you want to learn jiu jitsu, this is the place to go!','The atmosphere is welcoming, supportive, and competitive in all the right ways.','Very welcoming community, just started this month and I have learned more than I have in any other gym before.']),
faq=[
('Is BJJ the same as Jiu-Jitsu?','Yes. BJJ is short for Brazilian Jiu-Jitsu, and most people here just say Jiu-Jitsu. It is a grappling art: you take the fight to the ground, control the other person and finish with a joint lock or a choke.'),
('When are the Jiu-Jitsu classes?','Adults: Monday to Friday at 6:00 AM and 6:30 PM, Monday, Wednesday and Friday at 11:30 AM, and Saturday at 11:00 AM. Kids: Monday to Friday at 5:15 PM and Saturday at 10:00 AM.'),
('Do I need experience, or a gi?','Neither. Beginners join the regular classes from day one, and we have loaner gear. Come in a fitted shirt and shorts without pockets.'),
('I am out of shape. Should I wait?','No. Waiting to get fit first is how people never start. You set your own pace, sit out a round when you need one, and your conditioning comes from the classes.'),
('Is it safe?','A tap stops everything at once, and the coach runs every round. You choose when to tap. New people are matched with partners who know how to look after them.'),
('Who teaches BJJ here?',f'{SEAN}, an IBJJF Black Belt, leads the program. Black belts Xavier Torres and Paulo Games and brown belt Hana Radi coach with him. {L("/coaches","Read about each coach")}.'),
('How do you decide who gets a belt?','On skill. When you can do the work of the next belt on the mat, you are promoted. Attendance alone does not earn one.'),
('What does a membership cost?',f'We go over the options in person after your free class. The {L("/membership","All Access membership")} has no contract and covers Jiu-Jitsu, Muay Thai and every other class at the academy.'),
('Can I drop in from another academy?','Yes. A single adult class is $40 for visitors. On the first Saturday of each month the 11:00 AM class costs nothing, whatever team you train with.'),
('Do people come from Oviedo, Casselberry and Winter Park?',f'Yes. Oviedo Mall is about 2 miles from the academy, and parts of east Winter Park are about a mile away. {L("/find-us","See the road from your town")}.'),
('Is this Detroit Fight Company in Michigan?',f'No. The name is a nod to where {SEAN} grew up. The academy is in Winter Springs, Florida, in Seminole County, northeast of Orlando.'),
]))

# ---------------------------------------------------------------- ADULTS
P.append(dict(path='/adult-jiu-jitsu',crumb='Adult Jiu-Jitsu',title='Adult BJJ Classes, Winter Springs FL | Detroit Fight Company',
desc='Fourteen adult Jiu-Jitsu classes a week in Winter Springs: 6:00 AM, 11:30 AM, 6:30 PM and Saturday. Gi and No Gi. Beginners welcome. First class free.',
h1='Adult BJJ classes in Winter Springs',q='?program=gi',
lead='Fourteen classes a week at four different times of day. Beginners and black belts share the same mat, and the coach makes that work.',
photo=('sean-goolsby-head-coach','Head Coach Sean Goolsby watching a round'),
service=('Adult Brazilian Jiu-Jitsu','Adult Gi and No Gi Jiu-Jitsu classes, morning, midday, evening and Saturday.'),
body=
sec('When adults train',times(ADULT,'Adult Jiu-Jitsu, ages 15 and older')+f'<p>Gi and No Gi are spread through the week. The {L("/schedule","schedule page")} has the full timetable and a link to this week’s split.</p>',tint=True)
+sec('How the hour is used',
'<ul class="plain"><li><b>Movement.</b> Bridges, hip escapes, technical stand ups. The alphabet of the sport.</li><li><b>Technique.</b> One idea, shown from more than one angle, with the reason behind each step.</li><li><b>Positional work.</b> You start in the spot you just learned, and both people try to win it.</li><li><b>Rounds.</b> Full sparring. The coach pairs people up, calls the time and stops a round when something needs fixing.</li></ul>'
'<p>Evening and Saturday classes run ninety minutes, which leaves room for more rounds. The 6:00 AM and 11:30 AM classes are an hour, so you can be at your desk on time.</p>')
+sec('One room for every level',
f'<p>We do not run a separate beginner class. A new white belt drills beside people who have done this for years, and that is on purpose. Good partners teach you faster than other beginners can, and the coach puts you with ones who remember their own first month.</p>'
f'<p>If day one makes you nervous, read {L("/first-class","what happens in your first class")}. It is less dramatic than you think.</p>')
+sec('How you earn a belt',
'<p>By what you can do. We do not promote on attendance. When you can do the work of the next belt on the mat, you get it.</p>'
f'<p>{SEAN} makes that call. His own black belt came from Claudio Calasans in São Paulo, and it took him years of rounds to get it.</p>')
+sec('If you want to compete',
f'<p>Students enter local and regional tournaments, and the head coach still competes himself. If you want a plan for a specific event, that is what {L("/private-lessons","private lessons")} are good for. Competing is your choice, and plenty of people train for years without it.</p>')
+sec('Visiting from another team',
'<p>Train with us while you are in town. A single adult class is $40. On the first Saturday of the month, the 11:00 AM class is free for everyone. Text <a href="sms:3213862182">321-386-2182</a> with your name, your belt and the day you are coming.</p>')
+reviews(['The owner and professor Sean knows what he is doing. Fantastic warmup, technique and sparring!','He took the time to work with me, explain things, correct the little details, and understand where I am in my own martial arts journey.']),
faq=[
('How many days a week should I train?','Two or three is a strong start. You will remember more from three weeks of steady classes than from one heroic week.'),
('Am I too old for Jiu-Jitsu?','People start in their thirties, forties and later. You control the pace, and technique is what lets a smaller or older person handle a stronger one.'),
('Do women train here?',f'Yes. All adult classes are open to women and men, and brown belt {L("/coaches","Hana Radi")} is on the coaching staff.'),
('What is the youngest age for the adult class?','Fifteen. Younger students train in Kids Jiu-Jitsu, which starts at age 5.'),
]))

# ---------------------------------------------------------------- GI
P.append(dict(path='/gi-jiu-jitsu',crumb='Gi Jiu-Jitsu',parent=('/adult-jiu-jitsu','Adult Jiu-Jitsu'),title='Gi Jiu-Jitsu in Winter Springs, FL | Detroit Fight Company',
desc='Gi Jiu-Jitsu classes in Winter Springs with a 2026 Pan American Champion. Grips, guard and chokes, taught in detail. Loaner gear. First class free.',
h1='Gi Jiu-Jitsu in Winter Springs',q='?program=gi',
lead='The jacket changes everything. It gives you something to hold, and it gives your partner something to hold you with.',
service=('Gi Jiu-Jitsu','Brazilian Jiu-Jitsu trained in the gi, for adults, in Winter Springs, Florida.'),
body=
sec('What the gi teaches you',
'<p>A sleeve grip can stop a strong person cold. A collar grip can break their posture from across the mat. Learning who controls the grips, and how to strip them, is most of the battle.</p>'
'<p>It also takes away shortcuts. With that much friction you cannot slip out of a bad spot by being sweaty or quick. You have to know the escape. That is why time in the gi tends to make people precise.</p>')
+sec('What you will work on',
'<ul class="plain"><li><b>Grips.</b> Getting yours first, and breaking theirs.</li><li><b>Guard.</b> Fighting from your back with your legs, sleeves and collar, then sweeping to the top.</li><li><b>Passing.</b> Getting around those legs and staying there.</li><li><b>Chokes.</b> The lapel is a rope. You will learn to use it and to stay out of it.</li></ul>')
+sec('Taught by a Pan American Champion',
f'<p>{SEAN} won gold in the gi at the 2026 Pan IBJJF Jiu-Jitsu Championship, Master 1 Ultra Heavy. Xavier Torres, a second degree black belt who won gold in the gi at the 2016 IBJJF Spanish National, teaches adult classes too. {L("/coaches","More on both of them")}.</p>',tint=True)
+sec('Getting a gi',
f'<p>Do not buy one for your free class. We have loaner gear. When you are ready for your own, ask a coach what will fit you before you order. Prefer to train without one? See {L("/no-gi-jiu-jitsu","No Gi Jiu-Jitsu")}.</p>'),
faq=[
('When are the Gi classes?',f'They run inside the adult Jiu-Jitsu times: weekdays at 6:00 AM and 6:30 PM, Monday, Wednesday and Friday at 11:30 AM, and Saturday at 11:00 AM. The {L("/schedule","schedule page")} links to this week’s split between Gi and No Gi.'),
('Is the gi better for beginners?','It slows things down, which many new people like. It is not a rule. The best first class is the one at a time you can keep.'),
('Do tournaments use the gi?','Many do. The IBJJF runs separate Gi and No Gi events, and our coaches compete in both.'),
]))

# ---------------------------------------------------------------- NO GI
P.append(dict(path='/no-gi-jiu-jitsu',crumb='No Gi Jiu-Jitsu',parent=('/adult-jiu-jitsu','Adult Jiu-Jitsu'),title='No Gi Jiu-Jitsu in Winter Springs, FL | Detroit Fight Company',
desc='No Gi Jiu-Jitsu in Winter Springs with a European No Gi Champion. Takedowns, body locks, leg locks and chokes. All levels. First class free.',
h1='No Gi Jiu-Jitsu in Winter Springs',q='?program=no-gi',
lead='Take the jacket away and the grips go with it. What is left is balance, timing and pressure.',
photo=('sean-goolsby-ibjjf','Sean Goolsby in a black rash guard at an IBJJF No Gi event'),
service=('No Gi Jiu-Jitsu','Brazilian Jiu-Jitsu trained without the gi, for adults, in Winter Springs, Florida.'),
body=
sec('How it differs',
'<p>In the gi you can hang on to a sleeve and think. In No Gi that sleeve is gone, so you control people with underhooks, head position, wrists and your own weight. Positions change hands quickly, and standing still costs you.</p>'
'<p>It also opens the legs. Ankle locks, knee attacks and heel hooks are a real part of the modern game, so you learn to enter them, to finish them with control and to get out before they are a problem.</p>')
+sec('Who tends to love it',
'<ul class="plain"><li><b>Wrestlers.</b> Your takedowns already work. We add what happens after them.</li><li><b>Muay Thai students.</b> The clinch you know turns into the takedown you need.</li><li><b>People who like to move.</b> Rounds are quick and there is always a scramble.</li></ul>')
+sec('Your coach won Europe without the gi',
f'<p>{SEAN} made his international debut at the 2022 European IBJJF No Gi Championship and won black belt Ultra Heavy. He later finished an AJP Tour season ranked first in the world in No Gi, and he took silver at the 2026 Pan No Gi. {L("/sean-goolsby","His full record")}.</p>',tint=True)
+sec('What to wear',
f'<p>A rash guard and shorts without pockets or zippers, or a fitted athletic shirt if you do not own a rash guard yet. Spats are fine under shorts. That is the whole list.</p><p>Still deciding between the two? {L("/gi-or-no-gi","Gi or No Gi for beginners")} takes three minutes to read.</p>')
+sec('Class times',times(ADULT,'Adult Jiu-Jitsu, Gi and No Gi')+f'<p>Check the {L("/schedule","schedule")} for which classes are No Gi this week.</p>'),
faq=[
('Can I start with No Gi if I have never trained?','Yes. New people train in the same No Gi classes as everyone else. The coach pairs you with a careful partner and gives you one or two things to focus on.'),
('Are heel hooks allowed?','They are part of what we teach in adult No Gi, with control first. Talk to your coach before you use them in live rounds.'),
('Do kids train No Gi?',f'Kids have their own program, simply called {L("/kids-jiu-jitsu","Kids Jiu-Jitsu")}. At 15 they move to the adult classes.'),
]))

# ---------------------------------------------------------------- FIRST CLASS
P.append(dict(path='/first-class',crumb='Your first class',parent=('/adult-jiu-jitsu','Adult Jiu-Jitsu'),title='Your First Jiu-Jitsu Class in Winter Springs | What to Expect',
desc='Never tried Jiu-Jitsu? What to wear, what happens, whether you will spar and what comes next at Detroit Fight Company in Winter Springs. First class free.',
h1='Your first Jiu-Jitsu class',q='?program=gi',
lead='Everyone on the mat had a first day. Here is yours, start to finish, so nothing about it is a surprise.',
body=
sec('Before you leave home',
'<ul class="plain"><li><b>Wear</b> a fitted shirt or rash guard, and shorts with no pockets, zippers or buttons. Fingers and toes get caught in loose things.</li><li><b>Bring</b> water, a towel and sandals for walking off the mat.</li><li><b>Trim</b> your nails and take off rings, watches and earrings.</li><li><b>Eat</b> something light a couple of hours before, not right before.</li></ul><p>You do not need a gi, a mouthguard or any experience. Loaner gear is here for you.</p>')
+sec('Start to finish',
'<ol class="steps"><li><div><b>Ten minutes early.</b> Say hello at the front desk. We show you the changing rooms and the mat.</div></li>'
'<li><div><b>Meet your coach.</b> Mention old injuries. It takes thirty seconds and changes who you are paired with.</div></li>'
'<li><div><b>Warm up.</b> Some of it will feel odd, like moving across the floor on your hips. It is odd for everyone the first time.</div></li>'
'<li><div><b>Learn a technique.</b> You drill it slowly with a partner and ask as many questions as you like.</div></li>'
'<li><div><b>Live rounds.</b> You spar too. Your partner’s job is to keep you safe and give you something to solve. Your job is to breathe and tap early.</div></li>'
'<li><div><b>Afterward.</b> We ask how it went and answer questions about joining. If you want to think it over, think it over.</div></li></ol>')
+sec('Three things worth knowing',
'<div class="duo"><div><h3>Tapping is normal</h3><p>Two taps on your partner, or the word “tap,” and they let go at once. Good people do it all night. It means you learned something, not that you lost.</p></div>'
'<div><h3>You will be tired</h3><p>New people hold their breath and squeeze everything. That fades within a few classes. Rest when you need to.</p></div>'
'<div><h3>It feels like a lot</h3><p>You will not remember most of it. Take one detail home. Next time, take another.</p></div></div>',tint=True)
+sec('The weeks after',
f'<p>Pick two class times you can protect, and guard them like appointments. That matters more than which classes they are. After a month you will recognize positions. After three you will have a favorite one.</p><p>See the {L("/schedule","class schedule")}, or read how {L("/adult-jiu-jitsu","the adult program")} is built.</p>')
+reviews(['Neither one of us had ever done any kind of combat sports, grappling, or wrestling previously. Everyone at Detroit Fight Company was so kind and welcoming.','I really appreciated how much I was able to learn in just one session while still getting a serious workout in.'],h='From people who just did it'),
faqh='First day questions',faq=[
('Is the first class really free?','Yes. No card and no catch. Book a time and come train.'),
('Will I have to spar on day one?','Yes, in a way that suits a first day. The coach chooses your partner, and you can stop any time by tapping or saying so.'),
('Can I look around first?',f'Of course. To set up a visit, {CALL}.'),
('Can I bring a friend?','Yes. Each of you books a free class, and you can pick the same time.'),
]))

# ---------------------------------------------------------------- KIDS
P.append(dict(path='/kids-jiu-jitsu',crumb='Kids Jiu-Jitsu',title='Kids Jiu-Jitsu in Winter Springs, FL | Ages 5 and Up',
desc='Kids Jiu-Jitsu in Winter Springs for ages 5 and up. After school Monday to Friday at 5:15 PM and Saturday at 10:00 AM. Parents can watch. First class free.',
h1='Kids Jiu-Jitsu in Winter Springs',q='?program=kids',
lead='Your child learns to handle a bigger kid without throwing a punch, and to keep trying when something is hard. Ages 5 and up.',
photo=('luis-kids-coach','Kids coach Luis kneeling beside a young student holding a championship belt'),
service=('Kids Jiu-Jitsu','Brazilian Jiu-Jitsu classes for children ages 5 and up in Winter Springs, Florida.'),
body=
sec('Class times',times(KIDS,'Kids Jiu-Jitsu, ages 5 and up')+'<p>Six chances a week. Two is plenty to begin with. Students 15 and older train with the adults.</p>',tint=True)
+sec('What they actually learn',
'<ul class="plain"><li><b>Getting out.</b> How to escape when someone is on top of them, and stand back up safely.</li><li><b>Holding on.</b> How to control another child without hitting, so a scuffle ends instead of growing.</li><li><b>Losing well.</b> Everyone taps. They shake hands and go again, several times a night.</li><li><b>Listening.</b> Techniques have an order. Skip a step and it does not work, so they learn to pay attention.</li></ul>'
'<p>Submissions are part of kids Jiu-Jitsu too, taught with control while a coach runs every round.</p>')
+sec('Yes, kids spar',
'<p>Parents ask, so here is the straight answer. Your child will try the technique on a partner who is trying back. The coach matches kids by size, age and experience, and a tap ends the exchange.</p>'
'<p>We think this is the point. Confidence that comes from praise fades by Thursday. Confidence that comes from getting out of a hard spot tends to stay.</p>')
+sec('Who coaches',
f'<p>Luis coaches the kids program. He is a Marine veteran, a high school wrestling coach and an IBJJF Open winner at blue belt. John Venturini, a coach with medals from the IBJJF No Gi Pan and Worlds, works with the kids too. {L("/coaches","Meet both coaches")}.</p>')
+sec('For the parent on the bench',
'<p>Stay and watch. The room is open and you can see the whole mat. Or do not sit at all: the adult class starts at 6:30 PM, fifteen minutes after kids class ends, and one trip covers the family.</p>'
f'<p>Send your child in athletic clothes with no zippers or buttons, with water and sandals. We lend the gear while they get started. Homeschooling, or using a scholarship? See {L("/step-up-scholarship","Step Up For Students")}.</p>')
+sec('Kids Jiu-Jitsu near Oviedo, Casselberry and Winter Park',
f'<p>We are on Tuskawilla Road, about 2 miles from Oviedo Mall, 1.5 miles from Red Bug Lake Park and a mile from Lake Howell High School. The 5:15 PM start leaves time for homework and a snack after school. {L("/find-us","The best road from your side of town")}.</p>')
+reviews(['Coach Luis is great with the kids, and the entire staff is very friendly!','Their youth program is second to none. The coaches are real specialists who have spent many years training and competing at the highest levels.','My kids train jiu jitsu here, the best place where my kids have been, learning at a fast rate of speed.'],h='From parents and grandparents on Google'),
faqh='What parents ask',faq=[
('My child is shy. Will this be too much?','Shy kids often do well here, because the class gives them a job and a partner instead of a crowd. Come for the free class and let them decide.'),
('Will Jiu-Jitsu make my child aggressive?','It tends to do the opposite. Kids burn energy, learn rules for contact and find out that staying calm is what works.'),
('How do kids move up in belts?','By skill. A child is promoted when they can do the work on the mat. We do not promote on attendance.'),
('Is there Muay Thai for kids?',f'Yes. Youth Muay Thai runs Tuesday and Thursday at 4:30 PM, just before Kids Jiu-Jitsu. To find out if it suits your child, {CALL}.'),
('How is this different from karate?',f'Karate trains strikes, mostly in the air or on pads. Jiu-Jitsu trains holds and escapes on a live partner. {L("/jiu-jitsu-or-karate-for-kids","A fair comparison for parents")}.'),
]))

# ---------------------------------------------------------------- MUAY THAI
P.append(dict(path='/muay-thai',crumb='Muay Thai',title='Muay Thai in Winter Springs, FL | Detroit Fight Company',
desc='Muay Thai in Winter Springs with professional fighter Paulo Games. Monday to Wednesday at 8:00 PM, plus Muay Thai Fit every weeknight. First class free.',
h1='Muay Thai in Winter Springs',q='?program=muay-thai',
lead='Punches, kicks, knees, elbows and the clinch, taught by a man who does it for a living.',
photo=('paulo-games-muay-thai','Head Muay Thai Coach Paulo Games being interviewed in the cage with a championship belt'),
service=('Muay Thai classes','Muay Thai and kickboxing classes in Winter Springs, Florida, for adults and youth.'),
body=
sec('Class times',times(MT,'Muay Thai classes')+'<p>The 8:00 PM class starts the minute evening Jiu-Jitsu ends, so you can do both in one trip.</p>',tint=True)
+sec('Paulo Games',
f'<p>Paulo is a professional fighter with 31 MMA bouts since 2012 and a black belt in Muay Thai, Jiu-Jitsu and Kickboxing. He won twice in Bare Knuckle Fighting Championship in 2025, then won again in Miami in May 2026. Before Florida he ran his own academy in Brazil, so a nervous beginner is nothing new to him. {L("/paulo-games","More about Paulo")}.</p>')
+sec('What you learn',
'<ul class="plain"><li><b>Stance and range.</b> Where to stand so you can hit and not be hit.</li><li><b>Kicks.</b> The teep that keeps people off you and the roundhouse that makes them think twice.</li><li><b>Hands.</b> Punches that set up everything else.</li><li><b>Knees, elbows and the clinch.</b> The close range work that separates Muay Thai from most kickboxing.</li></ul>'
'<p>You hit pads and bags, then drill with a partner. Shin guards help for partner work. You can borrow gear while you get started.</p>')
+sec('Looking for kickboxing?',
'<p>You found it. Muay Thai is kickboxing with more tools: everything you expect, plus knees, elbows and standing grappling. If you mainly want the workout, try Muay Thai Fit at 6:45 PM. It is the cardio side of the same art, Monday to Friday.</p>')
+sec('Better together with Jiu-Jitsu',
f'<p>If you train {L("/adult-jiu-jitsu","Jiu-Jitsu")}, the clinch gives you a way in. If you came for striking, a few months of grappling means the ground stops being a mystery. The membership covers both, so the only cost is showing up.</p>')
+reviews(['Been going here since they’ve opened and I have loved every minute of it. Paulo and Sean do a great job at teaching Muay thai and Jiujitsu.','The schedule is surprisingly accommodating for everyone, and it has been working especially well for me as I’ve been able to train boxing and Muay Thai all while handling my other personal priorities.']),
faq=[
('Can a complete beginner start?','Yes. Paulo starts you with stance, balance and one or two strikes, and you build from there next to people with more experience.'),
('Will I get hit in my first class?','You will work pads and drill with a partner. Tell the coach it is your first class and he will match the work to you.'),
('What should I bring?','Workout clothes, water and a towel. Shin guards, gloves and wraps are worth buying later if you stick with it.'),
('Is there a class for kids?',f'Youth Muay Thai is Tuesday and Thursday, 4:30 PM to 5:15 PM. To ask whether it fits your child, {CALL}.'),
]))
