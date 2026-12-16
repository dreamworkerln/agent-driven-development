from pathlib import Path
from xml.sax.saxutils import escape
import math
OUT=Path(__file__).parent
FONT='DejaVu Sans, Arial, sans-serif'
INK='#17243a'; MUT='#52647a'; LINE='#9badc1'; BLUE='#1559a6'; TEAL='#087c79'; PURPLE='#7044a0'; RED='#b23240'; AMBER='#a66a13'; GREEN='#187552'; BG='#f6f8fc'; WHITE='#ffffff'; LIGHT='#e8f0fa'
class SVG:
 def __init__(self,w,h,title,desc):
  self.w=w;self.h=h;self.a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><desc>{escape(desc)}</desc>', '<defs>']
  for n,c in [('arrow',INK),('blue',BLUE),('teal',TEAL),('purple',PURPLE),('gray',MUT),('red',RED)]:
   self.a.append(f'<marker id="{n}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{c}"/></marker>')
  self.a.append('</defs>');self.rect(0,0,w,h,BG,rx=0)
 def add(self,s): self.a.append(s)
 def rect(self,x,y,w,h,fill=WHITE,stroke='none',sw=1,rx=10,dash=None):
  self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 def line(self,x1,y1,x2,y2,c=LINE,sw=1.5,dash=None,arrow=None):
  self.path([(x1,y1),(x2,y2)],c,sw,dash,arrow)
 def path(self,pts,c=LINE,sw=1.5,dash=None,arrow=None):
  d='M '+' L '.join(f'{x} {y}' for x,y in pts)
  self.add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'+(f' stroke-dasharray="{dash}"' if dash else '')+(f' marker-end="url(#{arrow})"' if arrow else '')+'/>')
 def text(self,x,y,t,size=18,c=INK,bold=False,anchor='start',lh=None,halo=False):
  if isinstance(t,str):t=t.split('\n')
  lh=lh or size*1.35
  self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{c}" text-anchor="{anchor}"'+(f' stroke="{WHITE}" stroke-width="6" paint-order="stroke" stroke-linejoin="round"' if halo else '')+'>')
  for i,s in enumerate(t): self.add(f'<tspan x="{x}" dy="{0 if i==0 else lh}">{escape(s)}</tspan>')
  self.add('</text>')
 def circle(self,x,y,r,fill,stroke='none',sw=1): self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def poly(self,pts,fill,stroke='none',sw=1):self.add(f'<polygon points="'+ ' '.join(f'{x},{y}' for x,y in pts)+f'" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def header(self,kicker,title,sub):
  self.rect(0,0,self.w,125,INK,rx=0)
  self.text(40,29,kicker,16,'#a9c8ed',True)
  self.text(40,72,title,34,WHITE,True)
  self.text(40,104,sub,18,'#d7e5f5')
 def footer(self,y):
  self.line(40,y,self.w-40,y,LINE,1)
  self.text(40,y+26,'ЭКСПЕРИМЕНТ • 16.12.2026 • agent-driven-development / dev @ 30ed8f56bb953b9cdb735fdd0a56ea114ba6cc5a',14,MUT)
  self.text(self.w-40,y+26,'ACOV-01–07: принято в design; реализация не начата. ACOV-08–10: открыты.',14,MUT,anchor='end')
 def save(self,name):
  (OUT/name).write_text('\n'.join(self.a+['</svg>']),encoding='utf-8')

# 01. Sequence diagram. Lifelines run through chronological stage frames.
W=2420; xs=[130,350,590,830,1070,1310,1550,1790]; note_x=1932; note_w=448
S=SVG(W,2625,'Архитектурно-документационный цикл: последовательность','Диаграмма последовательности с условными ветками, ожиданиями, блокирующими остановами, восстановлением и завершением.')
S.header('01 / SEQUENCE • СЦЕНАРИЙ A • TODO-ORIENTED','Агент: архитектурно-документационный цикл','От получения задания до проверки покрытия, согласованной публикации и приёмки. Время направлено сверху вниз.')
# Legend at top
# Symbols appear on side panels and in small markers on agent lifeline.
def mark(s,x,y,t,size=14):
 if t=='W':
  s.poly([(x,y-size),(x+size,y),(x,y+size),(x-size,y)],'#fff0d6',AMBER,2);s.text(x,y+5,'W',12,AMBER,True,'middle')
 elif t=='H':
  r=size; q=r*.45;s.poly([(x-q,y-r),(x+q,y-r),(x+r,y-q),(x+r,y+q),(x+q,y+r),(x-q,y+r),(x-r,y+q),(x-r,y-q)],'#fde7ea',RED,2);s.text(x,y+5,'H',12,RED,True,'middle')
 elif t=='R':
  r=size;s.poly([(x-r,y),(x-r/2,y-r),(x+r/2,y-r),(x+r,y),(x+r/2,y+r),(x-r/2,y+r)],'#e4edf9',BLUE,2);s.text(x,y+5,'R',12,BLUE,True,'middle')
 else:
  s.circle(x,y,size,'#dcf2e6',GREEN,2);s.circle(x,y,size-5,GREEN);s.text(x,y+4,'E',10,WHITE,True,'middle')
S.rect(40,141,W-80,113,WHITE,LINE,1,12)
for x,t,h,d in [(72,'W','WAIT · ожидание','Внешний результат; не считать успешным'),(666,'H','HALT · блокирующий останов','Не продолжать затронутую операцию'),(1260,'R','RECOVER · восстановление','Сохранить работу; восстановить/сверить HEAD'),(1850,'E','END · штатное завершение','Закрытие либо честный handoff')]:
 mark(S,x,173,t);S.text(x+24,169,h,17,INK,True);S.text(x+24,194,d,15,MUT)
S.line(70,225,139,225,INK,2,arrow='arrow');S.text(151,231,'запрос / действие',15,MUT)
S.line(460,225,529,225,MUT,2,'6 5','gray');S.text(540,231,'ответ / evidence',15,MUT)
S.text(900,231,'Точки условны: при срабатывании H/R — выход из текущей ветви; opt — по применимости. W/H/R/E раскрыты справа.',15,MUT)
participants=[('Владелец','Authority'),('Агент','Agent'),('L0 / Policies','PLAYBOOK'),('TODO / ADR','Записи работы'),('Архитектура','L1–L3'),('Код / Tests','L4 / Evidence'),('Check / Review','WF-21'),('Git / GDI / CI','Внешняя среда')]
for x,(a,b) in zip(xs,participants):
 S.rect(x-101,274,202,64, '#dceafa' if a=='Агент' else WHITE,BLUE if a=='Агент' else LINE,1.5,8)
 S.text(x,298,a,18,INK,True,'middle');S.text(x,321,b,15,MUT,False,'middle')
S.rect(note_x,274,note_w,64,INK,rx=8);S.text(note_x+18,299,'Контрольные точки',18,WHITE,True);S.text(note_x+18,321,'Условие и требуемое действие',15,'#d7e5f5')
# stage frames; draw before lifelines
stages=[(352,270,'01','Вход и идентичность','WF-01 / WF-02'),(632,239,'02','Нормативный маршрут','ACOV-04'),(881,308,'03','Анализ TODO и архитектурного влияния','WF-03 / WF-04 / WF-05 / WF-06'),(1199,274,'04','Регистрация и согласованное изменение L1–L4','ACOV-01–03 / WF-07 (только docs scope)'),(1483,325,'05','Двунаправленная ревизия и проверки','WF-21 (целевой) / WF-10 / WF-11'),(1818,405,'06','Checkpoint, публикация и внешние проверки','WF-19 / проектные правила'),(2233,306,'07','Приёмка либо handoff','WF-08 / ACOV-05')]
for y,h,num,title,wf in stages:
 S.rect(40,y,1870,h,WHITE,LINE,1,9);S.rect(40,y,1870,34,LIGHT,rx=8)
 S.text(56,y+23,num+'  '+title,17,INK,True);S.text(1890,y+23,wf,15,BLUE,True,'end')
 S.rect(note_x,y,note_w,h,WHITE,LINE,1,9)
for x in xs:
 S.line(x,338,x,2539,'#94a9c2',1.3,'5 7')
# messages and self actions; label with opaque halo.
def msg(y,a,b,lab,ret=False,sz=16):
 x1,x2=xs[a],xs[b];direction=1 if x2>x1 else -1
 S.line(x1+direction*2,y,x2-direction*5,y,MUT if ret else INK,1.9,'7 5' if ret else None,'gray' if ret else 'arrow')
 S.text((x1+x2)/2,y-8,lab,sz,MUT if ret else INK,False,'middle',halo=True)
def selfmsg(y,lab):
 x=xs[1];S.path([(x,y),(x+65,y),(x+65,y+21),(x+4,y+21)],BLUE,2,arrow='blue');S.text(x+76,y+13,lab,16,BLUE,True,halo=True)
def point(y,t,code):
 mark(S,xs[1],y,t,13);S.text(xs[1]-22,y+5,code,14,{'W':AMBER,'H':RED,'R':BLUE,'E':GREEN}[t],True,'end',halo=True)
def note(y,t,code,lines):
 col={'W':AMBER,'H':RED,'R':BLUE,'E':GREEN}[t]
 mark(S,note_x+24,y+3,t,12);S.text(note_x+44,y+7,code+' · '+lines[0],15,col,True)
 if len(lines)>1:S.text(note_x+44,y+28,lines[1:],14,MUT,lh=18)
# stage 1
msg(410,0,1,'Задание + разрешённый scope')
msg(452,1,2,'Читать AGENTS / PROGRESS')
msg(494,1,7,'Установить root / ref / HEAD / dirty')
msg(535,7,1,'Состояние checkout / опубликованная база',True)
point(575,'R','R01/02');point(603,'W','W05')
note(396,'R','R01',['Checkout утрачен','Восстановить через разрешённый pull.','Уцелевшие файлы сохранить отдельно.'])
note(468,'R','R02',['Другой агент / divergence','Не перезаписывать изменения; согласовать','синхронизацию, затем повторить вход.'])
note(548,'W','W05',['Ожидание pull','Возобновить только с проверенной базой.'])
# stage 2
msg(692,1,2,'Выбрать WF → required reading')
msg(737,2,1,'Правила, документы, ограничения',True)
selfmsg(776,'Сверить полномочия и применимость')
point(825,'H','H01/02');point(853,'W','W01')
note(677,'H','H01',['Нет полномочий','Не выполнять затронутую операцию.'])
note(737,'H','H02',['Пробел / конфликт норм','Нет документа или workflow; зафиксировать','источники и согласовать решение.'])
note(809,'W','W01',['Ожидание владельца','Разрешение / решение по конфликту.'])
# stage 3
msg(943,1,3,'TODO scope, AC, gates; dedup; ADR')
msg(985,1,4,'SYSTEM_MAP → L2 → L3; найти owner')
msg(1027,1,5,'Независимый поиск API / source / tests')
msg(1068,5,1,'Фактические механизмы и зависимости',True)
selfmsg(1094,'Классифицировать reuse / extend / new')
point(1128,'H','H03/04')
msg(1159,1,0,'Согласовать дизайн')
point(1177,'W','W01')
note(930,'H','H03',['Не определён owner / scope','Нет принятого контракта, есть blocker','или hard dependency → не реализовывать.'])
note(1018,'W','W01',['Согласование дизайна','Владелец утверждает scope / AC / ADR;','техническая готовность ≠ разрешение.'])
note(1106,'H','H04',['Пробел покрытия','Новый механизм не зарегистрирован:','устранить до его реализации.'])
# stage4
msg(1262,0,1,'Согласованный scope / разрешение',True)
msg(1303,1,4,'New: L1 + L2 + L3; existing: обновить')
msg(1345,1,3,'Зафиксировать влияние, scope, ссылки')
msg(1387,1,5,'Сверить реальные L4 и evidence (read)')
selfmsg(1422,'Поддерживать статусы по фактам')
point(1458,'H','H03/04')
note(1245,'H','H03',['Новый механизм обнаружен','Приостановить его реализацию;','уточнить границы и получить согласие.'])
note(1331,'H','H04',['Документация не синхронна','Не выдавать Planned / Partial за','Implemented или Verified.'])
S.text(note_x+18,1441,'Только разрешённая документационная работа;',14,MUT);S.text(note_x+18,1459,'продуктовый код в этом сценарии не меняется.',14,MUT)
# stage5
msg(1545,1,4,'Список A: зарегистрированные механизмы')
msg(1587,1,5,'Список B: независимо по исходникам')
selfmsg(1623,'Сопоставить A ↔ B; проверить L0–L4')
msg(1680,1,6,'docs.py / tasks.py / reviews.py; SELF_REVIEW')
msg(1721,6,1,'Диагностика, findings, evidence, limits',True)
msg(1763,1,3,'Записать Architecture Coverage / остаток')
point(1787,'H','H04/05')
note(1528,'H','H04',['Неполное покрытие / расхождение','Структурный PASS не означает','семантического PASS. Closure запрещён.'])
note(1614,'H','H05',['Проверка FAIL / недостаточна','Сохранить факты, устранить по разрешению;','повторить применимые проверки.'])
note(1702,'W','W04',['Независимый review (если нужен)','Точный кандидат отдельному ревьюеру;','SELF_REVIEW не заменяет независимость.'])
# stage6
msg(1880,1,3,'Checkpoint: TODO / REVIEW / PROGRESS')
msg(1922,1,7,'opt: разрешённый commit + GDI push')
msg(1964,7,1,'Пакет отправлен; ещё не PUBLISHED',True)
point(1996,'W','W02')
msg(2036,7,1,'Receipt: подтвердить HEAD / статус',True)
point(2064,'H','H06');point(2091,'R','R02')
msg(2133,1,7,'opt: CI отдельно разрешённого профиля')
point(2162,'W','W03')
msg(2193,7,1,'Фактический результат CI / evidence',True)
point(2210,'H','H05')
note(1860,'W','W02',['Ожидание receipt','Отправлено ≠ опубликовано; сохранить','план и не повторять upload произвольно.'])
note(1940,'H','H06',['Receipt отсутствует / отклонён','Не объявлять PUBLISHED; не отправлять','конкурирующий push на непроверенной базе.'])
note(2023,'R','R02',['CONFLICT / база изменилась','Согласовать интеграцию; вернуться к 01.'])
note(2091,'W','W03',['Ожидание CI (если применимо)','Только разрешённый профиль; CI не','запускается автоматически от push.'])
note(2170,'H','H05',['CI FAIL / INCONCLUSIVE','Не закрывать обязательный gate.'])
# stage7
msg(2294,1,6,'opt: независимая оценка exact candidate')
point(2317,'W','W04')
msg(2337,6,1,'Verdict + scope + limitations',True)
point(2365,'H','H07')
msg(2404,1,0,'DoD / AC / gates / evidence / решение')
point(2433,'W','W01')
msg(2471,0,1,'Явное решение владельца',True)
msg(2511,1,3,'alt: CLOSED или honest handoff')
point(2532,'E','E01')
note(2275,'H','H07',['Независимый gate не подтверждён','Не подменять self-review; ожидать','применимый независимый verdict.'])
note(2357,'W','W01',['Ожидание приёмки','Даже PASS всех gates не закрывает TODO','без полномочий владельца.'])
note(2443,'E','E01',['Штатный выход','Если closure разрешён: сохранить Result','и принятую ревизию, checkpoint WF-19.','Иначе: честный handoff без CLOSED.'])
S.footer(2570);S.save('01_agent_sequence.svg')

# 02. Communication / collaboration diagram. Hub-and-spoke, numbered messages.
C=SVG(1840,1300,'Агент и сущности: кооперация','Диаграмма кооперации агента с нормативами, TODO, архитектурой, исходниками, evidence, review и средой публикации.')
C.header('02 / COMMUNICATION • СЦЕНАРИЙ A','Кооперация: агент и его рабочие сущности','Номера сообщений задают логический порядок; цикл исправления возвращается к затронутому шагу. Не все операции обязательны.')
# zone cards, central agent; arrows terminate on edges
C.rect(36,144,548,1110,'#eef4fc','#c4d5e9',1,14);C.text(58,176,'НОРМЫ, РЕШЕНИЯ И ЗАДАЧА',17,BLUE,True)
C.rect(1256,144,548,1110,'#eef8f7','#c3dfdc',1,14);C.text(1278,176,'АРХИТЕКТУРНЫЕ И ФАКТИЧЕСКИЕ ДАННЫЕ',16,TEAL,True)
C.rect(608,144,624,1110,WHITE,LINE,1,14)
def obj(s,x,y,w,h,title,lines,col=BLUE):
 s.rect(x,y,w,h,WHITE,col,1.6,10);s.rect(x,y,w,35,col,rx=9);s.text(x+14,y+24,title,18,WHITE,True)
 s.text(x+15,y+60,lines,16,INK,lh=24)
# left nodes
obj(C,65,194,485,115,'Владелец / делегированный authority',['1 · Задание, согласие, полномочия','9 · Решение о приёмке / следующий шаг'])
obj(C,65,336,485,139,'AGENTS (L0) / PROGRESS',['2 · Вход: правила, HEAD, handoff','Маршрутизация к PLAYBOOK / policies','Проектные ограничения и разрешения'])
obj(C,65,502,485,139,'PLAYBOOK + нормативы',['3 · Trigger, required reading, gates','DOCUMENTATION / WORKFLOW / policies','Выбор WF-03/04/05/06/07/08/21'])
obj(C,65,668,485,165,'TODO · каноническая запись',['4 · Scope / AC / hard dependencies','Архитектурное влияние и DoD','8 · Факты, gates, coverage, Result','CLOSED только с полномочиями'])
obj(C,65,860,485,139,'ADR / Requirements',['4a · Принятое решение и причины','Нормативные требования и ограничения','ADR ↔ TODO: ACOV-09 ещё не принято'])
obj(C,65,1026,485,160,'Git / GDI / CI · по проекту',['0 · Проверить snapshot / pull при необходимости','8a · Commit / push, receipt при разрешении','8b · CI и результаты — отдельно','Не часть универсальной методологии'],PURPLE)
# right nodes
obj(C,1290,194,480,139,'L1 · SYSTEM_MAP',['5 · Найти механизм / owner / aliases','New: регистрация до реализации','Карта — навигация, не нормативный контракт'],TEAL)
obj(C,1290,360,480,139,'L2 · System Card / Overview',['5a · Scope / границы / interfaces / reuse','Design / Implementation / Verification','Может быть разделом L3'],TEAL)
obj(C,1290,526,480,139,'L3 · Specification / Contract',['5b · Поведение / инварианты / ошибки','Общий контракт допустим','Единственный нормативный источник'],TEAL)
obj(C,1290,692,480,139,'L4 · Source / Tests',['6 · Независимый поиск механизмов','Проверить реальную реализацию и тесты','Не ограничиваться списком из L1'],TEAL)
obj(C,1290,858,480,139,'Evidence · компактный результат',['6a · Exact revision, scope, метод, limits','Ссылка на внешний артефакт при наличии','Не подменять результат заявлением'],TEAL)
obj(C,1290,1024,480,164,'Checkers + REVIEW / Findings',['7 · Формальные проверки + WF-21','SELF_REVIEW или independent','Сверка L1–L4 ↔ source; finding → triage','Verdict не равен закрытию TODO'],TEAL)
# central agent anchor (wide enough and routes on vertical rails)
C.rect(740,423,360,370,INK,rx=18)
C.text(920,460,'«actor»',17,'#b4d2f3',anchor='middle');C.text(920,503,'АГЕНТ',34,WHITE,True,'middle')
C.line(775,525,1065,525,'#526780')
C.text(920,555,['Читает нормативы','Определяет owner / scope','Синхронизирует L1–L4','Проверяет в обе стороны','Фиксирует evidence','Останавливается при blocker'],18,WHITE,anchor='middle',lh=32)
C.rect(772,755,296,22,'#245a89',rx=6);C.text(920,771,'Работает только в разрешённом scope',12,WHITE,True,'middle')
# direct communication links; labels at central corridor; left and right number labels use halo.
left=[(252,454,'1 / 9'),(406,500,'2'),(572,548,'3'),(748,598,'4 / 8'),(929,650,'4a'),(1106,704,'0 / 8a / 8b')]
for i,(y,ay,lbl) in enumerate(left):
 # route from node to agent, elbow rail spaced in corridor
 rail=570+i*24
 pts=[(550,y),(rail,y),(rail,ay),(740,ay)]
 C.path(pts if i==0 else pts[::-1],BLUE if i!=5 else PURPLE,2,arrow='blue' if i!=5 else 'purple')
 C.text(720,ay-7,lbl,15,BLUE if i!=5 else PURPLE,True,'end',halo=True)
right=[(263,454,'5'),(429,500,'5a'),(595,548,'5b'),(761,598,'6'),(927,650,'6a'),(1106,704,'7')]
for i,(y,ay,lbl) in enumerate(right):
 rail=1270-i*24
 C.path([(1100,ay),(rail,ay),(rail,y),(1290,y)],TEAL,2,arrow='teal')
 C.text(1120,ay-7,lbl,15,TEAL,True,halo=True)
# notes outside central box
C.rect(666,185,508,167,'#f3f6fa',LINE,1,10)
C.text(685,213,'Логика обмена',18,INK,True)
C.text(685,242,['0–3: вход и нормативный маршрут','4–6a: TODO, архитектура и реальные L4','7–9: проверки, checkpoint и приёмка','Стрелка — основной запрос; ответы обратно.'],16,MUT,lh=25)
C.rect(740,870,360,170,'#fff5e3','#e6c898',1,10)
C.text(757,900,'Границы ответственности',17,AMBER,True)
C.text(757,929,['Код — объект исследования.','Ревизия не разрешает исправления,','CI или публикацию. SELF_REVIEW','не заменяет независимый verdict.'],15,INK,lh=24)
C.rect(740,1085,360,101,'#e6f3eb','#b4d5c2',1,10)
C.text(757,1114,'Обратная связь',17,GREEN,True)
C.text(757,1140,['Finding / blocker → согласованный шаг','или handoff, не автоисправление.'],14,INK,lh=23)
C.footer(1262);C.save('02_agent_communication.svg')

# 03. Descriptive class diagram: UML-like conceptual model. Associations in routed channels.
D=SVG(2220,1650,'Модель описательных сущностей','UML-подобная модель сущностей Agent-driven development. Поля и связи концептуальны, не схема хранения.')
D.header('03 / CLASS MODEL • СЦЕНАРИЙ A','Описательные сущности и их связи','Концептуальная модель документов, ролей и проверяемых утверждений; не схема C++ и не утверждённый формат хранения.')
# horizontal bands and node helper
D.rect(35,145,2150,265,'#edf3fc','#c4d5e9',1,12);D.text(53,174,'A · РОЛИ, МАРШРУТ И ЗАДАЧА',17,BLUE,True)
D.rect(35,433,2150,431,'#edf8f6','#b7d9d3',1,12);D.text(53,462,'B · АРХИТЕКТУРНЫЕ ПРЕДСТАВЛЕНИЯ L0–L4',17,TEAL,True)
D.rect(35,887,2150,365,'#f3eef9','#d6c6e7',1,12);D.text(53,916,'C · ПРОВЕРКА, РЕВЬЮ И EVIDENCE',17,PURPLE,True)
D.rect(35,1275,2150,286,'#f3f5f8','#ccd4de',1,12);D.text(53,1304,'D · CHECKPOINT И ПРОЕКТНАЯ СРЕДА (ОПЦИОНАЛЬНО)',17,MUT,True)
# class boxes
classes={}
def cls(key,x,y,w,h,title,attrs,col=BLUE):
 classes[key]=(x,y,w,h);D.rect(x,y,w,h,WHITE,col,1.5,7);D.rect(x,y,w,35,col,rx=6);D.text(x+w/2,y+24,title,18,WHITE,True,'middle');D.text(x+13,y+59,attrs,15,INK,lh=22)
cls('owner',65,199,305,147,'Authority',['+ разрешённый scope','+ design / closure decision','+ delegated rights'])
cls('agent',460,199,320,147,'Agent',['+ role / permissions','+ current scope / target','+ self / independent'])
cls('wf',870,199,380,147,'Workflow',['+ WF-ID / trigger','+ required reading / steps','+ gates / result / exceptions'])
cls('todo',1340,199,810,178,'TODO',['+ TODO-ID, Scope, Acceptance Criteria, hard dependencies','+ Design: DRAFT / ACCEPTED','+ Execution / Verification (независимые оси)','+ Architecture Coverage* / Result / closure evidence'])
cls('norm',65,493,310,149,'NormativeDocument',['+ path / heading','+ rules / applicability','+ AGENTS → routing'],TEAL)
cls('map',460,493,320,149,'SystemMapEntry · L1',['+ Mechanism ID* / aliases','+ owner / boundary','+ L2 route / stage'],TEAL)
cls('mech',870,493,380,149,'ArchitectureMechanism',['+ responsibility / boundary','+ contract / ownership','+ reusable capability'],TEAL)
cls('card',1340,493,395,192,'SystemCard · L2',['+ Mechanism ID* / Scope','+ owner / interfaces / reuse','+ Design / Implementation','+ Verification / typed links*','+ separate or L3 section'],TEAL)
cls('spec',1815,493,335,149,'Specification · L3',['+ behavior / invariants','+ canonical normative scope','+ common contract possible'],TEAL)
cls('adr',65,712,310,119,'ADR',['+ ADR-ID / decision / rationale','+ status / provenance'],TEAL)
cls('req',460,712,320,119,'Requirement',['+ normative requirement','+ scope / constraints'],TEAL)
cls('source',870,712,380,119,'SourceArtifact · L4',['+ path / symbol / revision','+ actual behavior'],TEAL)
cls('test',1815,712,335,119,'TestArtifact · L4',['+ path / test identity','+ actual scope / outcome'],TEAL)
cls('coverage',65,949,435,170,'CoverageAssessment*',['+ scope / affected mechanisms','+ L0–L4 routes / impact','+ structural + semantic judgment','+ PASS / FAIL / not checked†'],PURPLE)
cls('check',582,949,370,170,'CheckResult',['+ command / exit / actual output','+ target / method / limitations','+ structural result ≠ closure','+ docs / tasks / reviews / tests'],PURPLE)
cls('review',1034,949,500,170,'Review',['+ REVIEW-ID / target / base / scope','+ mode / status / verdict','+ Audit Coverage / limitations','+ WF-21* uses existing model'],PURPLE)
cls('finding',1616,949,534,170,'Finding',['+ F-ID (local to Review)','+ severity / confidence / type / origin','+ blocking / location / contract','+ evidence / observable AC'],PURPLE)
cls('evidence',1034,1153,500,76,'Evidence',['+ exact revision / result / scope / locator'],PURPLE)
cls('snapshot',65,1340,455,155,'ProjectSnapshot',['+ repository / branch / HEAD','+ clean or reconstructible dirty state','+ project-specific permissions'],MUT)
cls('checkpoint',610,1340,500,155,'Checkpoint / PROGRESS',['+ actual state / next action','+ blockers / uncompleted scope','+ publication / CI facts'],MUT)
cls('pub',1200,1340,440,155,'Publication (project-specific)',['+ Git commit / Push ID / receipt','+ sent ≠ PUBLISHED','+ GDI optional'],MUT)
cls('ci',1730,1340,420,155,'CI Job (if authorized)',['+ Job ID / revision / profile','+ status / result / artifacts','+ separate permission'],MUT)
# edges mostly adjacent, labels in routes, use orthogonal lines with open corridor.
def assoc(pts,label,x,y,col=MUT,dash=None,arr=None,anchor='middle'):
 D.path(pts,col,1.8,dash,arr);D.text(x,y,label,14,col,True,anchor,halo=True)
assoc([(370,264),(460,264)],'разрешает',415,250,BLUE,arr='blue')
assoc([(780,264),(870,264)],'выбирает',825,250,BLUE,arr='blue')
assoc([(1250,264),(1340,264)],'применяет',1295,250,BLUE,arr='blue')
# workflow normative line in channel at y 391 and x 215
assoc([(1060,346),(1060,386),(220,386),(220,493)],'1..* нормативов',700,380,BLUE,arr='blue')
# TODO affected mechanism through B top gap
assoc([(1600,377),(1600,420),(1120,420),(1120,493)],'затрагивает 0..*',1360,413,BLUE,arr='blue')
# architecture band left-right chains
assoc([(375,554),(460,554)],'маршрут',418,542,TEAL,arr='teal')
assoc([(780,554),(870,554)],'1 : 1',825,542,TEAL,arr='teal')
assoc([(1250,554),(1340,554)],'L2*',1295,542,TEAL,arr='teal')
assoc([(1735,554),(1815,554)],'L3',1775,542,TEAL,arr='teal')
# mechanism -> source below
assoc([(1060,642),(1060,712)],'реализуется',1150,680,TEAL,arr='teal')
# card -> source and tests, along lower channel
assoc([(1455,685),(1455,755),(1250,755)],'Source',1360,743,TEAL,arr='teal')
assoc([(1670,685),(1670,755),(1815,755)],'Tests',1740,743,TEAL,arr='teal')
# ADR / req -> normative shared contract as conceptual dashed route below rows, no overlap
assoc([(375,772),(460,772)],'учитывает',418,759,MUT,'5 5')
# Requirements govern applicable specifications; avoid duplicate long visual link.
D.text(620,684,'Определяет применимые требования L3',14,TEAL,False,'middle')
# Explicit TODO-to-assessment and TODO-to-review associations routed on outer rails.
assoc([(1800,199),(1800,187),(22,187),(22,1030),(65,1030)],'Architecture Coverage* (для TODO)',1040,182,PURPLE,'6 5','purple')
assoc([(2150,300),(2198,300),(2198,934),(1440,934),(1440,949)],'Review ↔ TODO: 0..* / 0..* по scope',1810,928,PURPLE,'6 5')
# coverage, check, review, finding
assoc([(582,1030),(500,1030)],'вход',541,1017,PURPLE,arr='purple')
assoc([(1034,1030),(952,1030)],'учитывает',993,1017,PURPLE,arr='purple')
assoc([(1534,1030),(1616,1030)],'0..*',1575,1017,PURPLE,arr='purple')
# source / test down to audit, coverage relation
assoc([(1060,831),(1060,879),(1284,879),(1284,949)],'проверяет реальность',1175,872,PURPLE,arr='purple')
assoc([(620,831),(620,875),(280,875),(280,949)],'сверяет контракты',450,868,PURPLE,'6 5','purple')
# review evidence link + check evidence, coverage evidence
assoc([(1284,1119),(1284,1153)],'',1284,1140,PURPLE,arr='purple')
assoc([(767,1119),(767,1191),(1034,1191)],'0..* evidence',889,1184,PURPLE,arr='purple')
assoc([(280,1119),(280,1220),(1034,1220)],'обосновывается evidence',630,1213,PURPLE,arr='purple')
# coverage -> TODO visual separate long route on right? better label association as dashed route via outside left? TODO top right and coverage bottom left, use explicit endpoint references not add clutter. Add callout at C bottom right.
D.rect(1620,1153,530,76,'#faf6ff','#d6c6e7',1,8);D.text(1634,1177,'TODO содержит CoverageAssessment*.',15,PURPLE,True);D.text(1634,1202,'Review связан с TODO по scope; не каждый TODO требует Review.',13,MUT)
# snapshot checkpoint publication CI
assoc([(520,1417),(610,1417)],'состояние',565,1404,MUT,arr='gray')
assoc([(1110,1417),(1200,1417)],'opt',1155,1404,MUT,arr='gray')
assoc([(1640,1417),(1730,1417)],'opt',1685,1404,MUT,'6 5','gray')
assoc([(1284,1229),(1284,1266),(860,1266),(860,1340)],'результаты → checkpoint',1072,1259,MUT,arr='gray')
D.text(62,1535,'* ACOV-01–07: принятая целевая модель; точный формат ещё не утверждён.   † Иллюстративные значения; ACOV-08 открыт.',15,MUT)
D.text(62,1586,'Сплошная линия — логическая связь / маршрут; пунктир — условная либо межуровневая связь. 0..* / 1..* — концептуальные кратности.',15,MUT)
D.text(62,1610,'ADR ↔ TODO — тема ACOV-09, намеренно не закреплена как обязательная схема. Поля классов описательные, не утверждённые JSON/Markdown schemas.',15,MUT)
D.footer(1618);D.save('03_agent_class_model.svg')
