"""ResolveIQ service desk. Uses the existing db.py, classifier.py and logic.py."""
from html import escape
from datetime import datetime
import pandas as pd
import streamlit as st
import mysql.connector
import os
import sys
from classifier import train_model
from logic import priority, validate_ticket, TRANSITIONS

st.set_page_config(page_title='ResolveIQ | Service desk', layout='wide', initial_sidebar_state='expanded')
mode = os.getenv("DB_MODE", "local")
if mode == "demo":
    from demo_desk import DemoDesk

    if "demo_desk" not in st.session_state:
        st.session_state.demo_desk = DemoDesk()
    db = st.session_state.demo_desk
    st.info("Demo • Use fictional details. Reload the page to reset your tickets.")
elif mode in {"local", "cloud"}:
    import db

    if mode == "local" and sys.platform != "darwin":
        st.error("Local MySQL uses macOS Keychain. Try DB_MODE=demo as shown in the README.")
        st.stop()
    if mode == "cloud":
        if any(not os.getenv(name) for name in ("DB_HOST", "DB_USER", "DB_PASSWORD")):
            st.error("Set DB_HOST, DB_USER and DB_PASSWORD for the cloud connection.")
            st.stop()
        try:
            port = int(os.getenv("DB_PORT", "4000"))
        except ValueError:
            port = 0
        if not 1 <= port <= 65535:
            st.error("Set DB_PORT to a valid port number between 1 and 65535.")
            st.stop()
else:
    st.error("Set DB_MODE to demo, local or cloud.")
    st.stop()

st.markdown('''<style>
:root{--ink:#172331;--muted:#66758a;--line:#e0e5ec;--accent:#2859c5;}
.stApp{background:#f7f8fa;color:var(--ink);}
[data-testid="stHeader"]{background:#f7f8fa;}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e0e5ec;}
[data-testid="stSidebar"] > div:first-child{padding-top:0;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#66758a;}
[data-testid="stSidebar"] button{justify-content:flex-start;border:0;border-radius:6px;padding:.65rem .8rem;}
[data-testid="stSidebar"] button[kind="secondary"]{background:transparent;color:#475569;}
[data-testid="stSidebar"] button[kind="primary"]{background:#eaf0ff;color:#234eb2;}
[data-testid="stSidebar"] button:hover{background:#f0f3f8;}
.block-container{max-width:1500px;padding:2.2rem 2.8rem 3rem;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][data-test-scroll-behavior]{border-color:#e0e5ec;}
[data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:9px;}
h1,h2,h3{color:#172331!important;letter-spacing:-.035em;}
h1{font-size:2rem!important;padding-top:0!important;}h2{font-size:1.15rem!important;}h3{font-size:1rem!important;}
.stButton button,.stDownloadButton button{border-radius:6px;font-weight:550;}
.stButton button[kind="primary"]{background:#2859c5;border-color:#2859c5;color:white;}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:#fff;}
.brand{display:flex;align-items:center;gap:11px;margin:12px 0 25px;color:#172331;}
.mark{width:34px;height:34px;background:#2859c5;border-radius:8px;display:grid;place-items:center;color:white;flex-shrink:0;}
.brand strong{font-size:20px;letter-spacing:-.8px;}.brand small{display:block;color:#66758a;font-size:11px;}
.navlabel{font-size:11px;font-weight:650;letter-spacing:.07em;color:#8290a2;margin:18px 0 6px;}
.crumb{font-size:12px;color:#78869a;margin-bottom:13px;}.crumb b{color:#334155;font-weight:600;}
.metric{background:white;border:1px solid #e0e5ec;border-radius:9px;padding:16px 18px;min-height:117px;}
.metric .label{display:flex;justify-content:space-between;align-items:center;font-size:13px;font-weight:550;color:#58677b;}
.metric .value{font-size:32px;font-weight:650;letter-spacing:-1.4px;line-height:1.45;font-variant-numeric:tabular-nums;}
.metric .note{font-size:12px;color:#718096;}.mini-icon{color:#8491a4;}
.panel{background:white;border:1px solid #e0e5ec;border-radius:9px;padding:19px 20px;min-height:282px;}
.panel h3{margin:0!important;padding:0!important;}.sub{font-size:12px;color:#718096;margin:5px 0 18px;}
.barrow{display:grid;grid-template-columns:84px 1fr 28px;align-items:center;gap:10px;margin:15px 0;font-size:12px;color:#475569;}
.track{height:9px;background:#eef1f5;border-radius:3px;overflow:hidden;}.fill{height:100%;background:#5278ca;border-radius:3px;}
.legend{display:flex;align-items:center;gap:8px;font-size:12px;color:#526176;margin:9px 0;}.dot{width:8px;height:8px;border-radius:50%;display:inline-block;}.legend b{margin-left:auto;color:#263547;}
.donutwrap{display:flex;align-items:center;gap:20px;}.donutwrap svg{width:43%;max-width:150px;flex-shrink:0;}.legendbox{flex:1;}
.tablepanel{background:white;border:1px solid #e0e5ec;border-radius:9px;overflow:hidden;}.tablehead{padding:18px 20px;border-bottom:1px solid #e0e5ec;}.tablehead strong{font-size:15px;}.scrolltable{overflow-x:auto;}
.ri-table{width:100%;border-collapse:collapse;font-size:13px!important;white-space:nowrap;text-align:left;}.ri-table th{background:#f8fafc;color:#64748b;font-size:11px;font-weight:600;padding:11px 15px;text-align:left;border-bottom:1px solid #e0e5ec;}.ri-table td{padding:13px 15px;border-bottom:1px solid #edf0f4;color:#344256;vertical-align:middle;}.ri-table tr:last-child td{border-bottom:0;}.ri-table tr:hover td{background:#fafbfe;}.ri-table .id{color:#2859c5;font-weight:600;}.subject{max-width:330px;overflow:hidden;text-overflow:ellipsis;font-weight:550;color:#233247;}.secondaryline{font-size:11px;color:#78869a;margin-top:4px;}.pill{display:inline-flex;gap:6px;align-items:center;border-radius:4px;padding:3px 7px;font-size:11px;font-weight:550;}.tablefoot{padding:11px 18px;color:#718096;font-size:12px;border-top:1px solid #e0e5ec;}
.workspace{border:1px solid #e0e5ec;border-radius:7px;padding:12px;font-size:12px;color:#64748b;margin-top:24px;}.workspace strong{display:block;color:#334155;}.detailbox{background:white;border:1px solid #e0e5ec;border-radius:8px;padding:18px;}.detailbox p{white-space:pre-wrap;overflow-wrap:anywhere;}.empty{padding:28px;text-align:center;color:#718096;font-size:13px;}
@media(max-width:800px){.block-container{padding:2rem 1rem;}.donutwrap{flex-wrap:wrap;}.subject{max-width:180px;}}
</style>''', unsafe_allow_html=True)

STATUS = {'Open':('#a45d13','#fff3df'), 'In progress':('#2859c5','#eaf0ff'), 'Resolved':('#247552','#e7f5ee')}
PRIORITY = {'Critical':('#b42318','#feeceb'), 'High':('#a45d13','#fff3df'), 'Medium':('#526176','#edf1f6'), 'Low':('#247552','#e7f5ee')}

def e(value):
    return escape(str(value if value is not None else '—'), quote=True)

def html(value):
    st.markdown(value, unsafe_allow_html=True)

def pill(value, colors):
    fg,bg = colors.get(value,('#526176','#edf1f6'))
    return f'<span class="pill" style="color:{fg};background:{bg}"><span class="dot" style="background:{fg}"></span>{e(value)}</span>'

def date(value):
    return value.strftime('%d %b %Y') if hasattr(value,'strftime') else e(value)

@st.cache_resource
def model():
    return train_model()

def navigate(page):
    st.session_state.page = page

def heading(page, title, subtitle, action=False):
    html(f'<div class="crumb">Workspace &nbsp;/&nbsp; <b>{e(page)}</b></div>')
    left,right=st.columns([4,1])
    with left:
        st.title(title)
        st.caption(subtitle)
    if action:
        with right:
            st.button('＋ New incident', type='primary', use_container_width=True, on_click=navigate, args=('New incident',), key='top_new')

def metric(label,value,note,symbol):
    html(f'<div class="metric"><div class="label">{e(label)}<span class="mini-icon">{e(symbol)}</span></div><div class="value">{e(value)}</div><div class="note">{e(note)}</div></div>')

def incident_table(rows,title=None):
    header=f'<div class="tablehead"><strong>{e(title)}</strong></div>' if title else ''
    body=[]
    for r in rows:
        body.append(f'<tr><td class="id">INC-{int(r["ticket_id"]):04d}</td><td><div class="subject" title="{e(r["description"])}">{e(r["description"])}</div><div class="secondaryline">{e(r["employee"])}</div></td><td>{e(r["category"])}</td><td>{pill(r["priority"],PRIORITY)}</td><td>{pill(r["status"],STATUS)}</td><td>{date(r["created_at"])}</td></tr>')
    content='<div class="scrolltable"><table class="ri-table"><thead><tr><th>Incident</th><th>Subject / requester</th><th>Category</th><th>Priority</th><th>Status</th><th>Created</th></tr></thead><tbody>'+''.join(body)+'</tbody></table></div>' if body else '<div class="empty">No incidents match this view.</div>'
    html(f'<div class="tablepanel">{header}{content}<div class="tablefoot">{len(rows)} incident(s) shown</div></div>')

def export(rows,key):
    if not rows: return
    frame=pd.DataFrame(rows)
    for col in frame.select_dtypes(include=['object','string']).columns:
        frame[col]=frame[col].map(lambda v: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
    st.download_button('Export CSV',frame.to_csv(index=False),f'resolveiq-{key}.csv','text/csv',key='export_'+key)

def distribution(report):
    peak=max([int(r['total']) for r in report]+[1])
    bars=''.join(f'<div class="barrow"><span>{e(r["category"])}</span><div class="track"><div class="fill" style="width:{100*int(r["total"])/peak:.2f}%"></div></div><b>{int(r["total"])}</b></div>' for r in report)
    html(f'<div class="panel"><h3>Incidents by category</h3><div class="sub">All recorded incidents</div>{bars or "No category data"}</div>')

def status_chart(counts):
    total=sum(counts.values()); circumference=251.327; offset=0; arcs=[]; legends=[]
    for label,count in counts.items():
        color=STATUS[label][0]; length=circumference*count/total if total else 0
        if count: arcs.append(f'<circle cx="60" cy="60" r="40" fill="none" stroke="{color}" stroke-width="13" stroke-dasharray="{length:.3f} {circumference-length:.3f}" stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 60 60)"/>')
        offset+=length
        legends.append(f'<div class="legend"><span class="dot" style="background:{color}"></span>{label}<b>{count}</b></div>')
    svg=f'<svg viewBox="0 0 120 120" role="img" aria-label="Incident status distribution"><circle cx="60" cy="60" r="40" fill="none" stroke="#edf1f6" stroke-width="13"/>{"".join(arcs)}<text x="60" y="59" text-anchor="middle" font-size="24" font-weight="650" fill="#172331">{total}</text><text x="60" y="73" text-anchor="middle" font-size="9" fill="#718096">INCIDENTS</text></svg>'
    html(f'<div class="panel"><h3>Incident status</h3><div class="sub">Current distribution across the queue</div><div class="donutwrap">{svg}<div class="legendbox">{"".join(legends)}</div></div></div>')

if 'page' not in st.session_state: st.session_state.page='Overview'
with st.sidebar:
    html('<div class="brand"><div class="mark"><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><path d="M4 5h16v10H9l-5 4z"/><path d="m9 10 2 2 4-4"/></svg></div><div><strong>ResolveIQ</strong><small>Service management</small></div></div>')
    html('<div class="navlabel">WORKSPACE</div>')
    for label,icon in [('Overview','▦'),('Incidents','☷'),('New incident','＋'),('Reports','▥')]:
        st.button(f'{icon}  {label}', key='nav_'+label, type='primary' if st.session_state.page==label else 'secondary', use_container_width=True,on_click=navigate,args=(label,))
    workspace = {"demo": "Temporary demo", "local": "Local MySQL", "cloud": "Cloud MySQL"}[mode]
    html(f'<div class="navlabel">ENVIRONMENT</div><div class="workspace"><strong>{workspace}</strong>Demo records only</div>')
    st.caption('ResolveIQ · Service desk prototype')

page=st.session_state.page
try:
    if page=='Overview':
        heading(page,'Service overview','Track incoming incidents and the current support workload.',True)
        rows=db.tickets(); counts={s:sum(r['status']==s for r in rows) for s in STATUS}; total=len(rows)
        for col,values in zip(st.columns(4), [('Total incidents',total,'All recorded incidents','▤'),('Open',counts['Open'],'Awaiting investigation','○'),('In progress',counts['In progress'],'Currently being handled','◷'),('Resolved',counts['Resolved'],f'{counts["Resolved"]/total:.0%} resolution rate' if total else 'No incidents yet','✓')]):
            with col: metric(*values)
        critical=sum(r['priority']=='Critical' and r['status']!='Resolved' for r in rows)
        st.caption(f'{critical} active critical incident(s) · {counts["Open"]+counts["In progress"]} active incidents')
        a,b=st.columns([1.2,1]);
        with a: distribution(db.report())
        with b: status_chart(counts)
        incident_table(rows[:6],'Recent incidents')
        st.button('View all incidents →',on_click=navigate,args=('Incidents',))
    elif page=='New incident':
        heading(page,'Create incident','Record a technical issue and review its classification before submitting.')
        left,right=st.columns([1.5,1]);
        with left:
            with st.container(border=True):
                st.subheader('Incident details')
                name=st.text_input('Requester name',max_chars=100,placeholder='e.g. Alex Morgan')
                description=st.text_area('Issue description',max_chars=1000,height=165,placeholder='Describe the issue and what is affected.')
                a,b=st.columns(2)
                impact=a.selectbox('Business impact',[1,2,3],format_func=lambda x:['One employee','Department','Company'][x-1])
                urgency=b.selectbox('Urgency',[1,2,3],format_func=lambda x:['Minor inconvenience','Work partly blocked','Work stopped'][x-1])
        with right:
            with st.container(border=True):
                st.subheader('Classification & priority')
                available=db.categories()
                if not available: st.warning('No categories configured.'); st.stop()
                suggestion=str(model().predict([description])[0]) if len(description.strip())>=10 else None
                category=st.selectbox('Category',available,index=available.index(suggestion) if suggestion in available else 0,key='category_'+str(suggestion))
                st.caption(f'Model suggestion: {suggestion}' if suggestion else 'Enter at least 10 characters for a suggestion.')
                level=priority(impact,urgency)
                html('<div style="margin:12px 0;font-size:13px">Calculated priority &nbsp;'+pill(level,PRIORITY)+'</div>')
                st.caption('Review the suggested category. The model was trained on synthetic examples.')
                if st.button('Submit incident',type='primary',use_container_width=True):
                    try:
                        validate_ticket(name,description)
                        number=db.add_ticket(name,description,category,level)
                        st.session_state.notice=f'Incident INC-{number:04d} created.'
                        navigate('Incidents'); st.rerun()
                    except ValueError as exc: st.warning(str(exc))
    elif page=='Incidents':
        heading(page,'Incidents','Search, review and manage the service desk queue.',True)
        if 'notice' in st.session_state: st.success(st.session_state.pop('notice'))
        a,b,c,d=st.columns([2.2,1,1,1]); search=a.text_input('Search',placeholder='ID, requester or issue'); status=b.selectbox('Status',['All',*STATUS]); p=c.selectbox('Priority',['All',*PRIORITY]); category=d.selectbox('Category',['All',*db.categories()])
        rows=db.tickets(None if status=='All' else status)
        rows=[r for r in rows if (p=='All' or r['priority']==p) and (category=='All' or r['category']==category) and (not search.strip() or search.strip().lower() in ' '.join(str(r[k]) for k in ['ticket_id','employee','description','category']).lower() or search.strip().lower()==f'inc-{r["ticket_id"]:04d}')]
        export(rows,'incidents'); incident_table(rows)
        if rows:
            by_id={r['ticket_id']:r for r in rows}; number=st.selectbox('Open incident details',list(by_id),format_func=lambda n:f'INC-{n:04d} · {by_id[n]["employee"]}')
            r=by_id[number]; left,right=st.columns([1.5,1]);
            with left:
                with st.container(border=True):
                    st.subheader(f'INC-{number:04d}'); st.caption(f'Requested by {r["employee"]} · {date(r["created_at"])}')
                    html(f'<div class="detailbox"><p>{e(r["description"])}</p>{pill(r["priority"],PRIORITY)} &nbsp; {pill(r["status"],STATUS)}</div>')
                    st.subheader('Activity history'); history=db.history(number)
                    if history: st.dataframe(pd.DataFrame(history).rename(columns={'old_status':'From','new_status':'To','changed_at':'Changed at'}),hide_index=True,use_container_width=True)
                    else: st.caption('No status changes recorded.')
            with right:
                with st.container(border=True):
                    st.subheader('Update status'); options=TRANSITIONS.get(r['status'],[])
                    if options:
                        next_status=st.selectbox('New status',options,key=f'transition_{number}_{r["status"]}')
                        if st.button('Save changes',type='primary',use_container_width=True):
                            try:
                                db.update_status(number,next_status); st.session_state.notice='Incident status updated.'; st.rerun()
                            except ValueError as exc: st.warning(str(exc))
                    else: st.caption('This incident has no further status transitions.')
    elif page=='Reports':
        heading(page,'Reports','Review workload and resolution performance by category.')
        rows=db.tickets(); report=db.report(); total=len(rows); resolved=sum(r['status']=='Resolved' for r in rows)
        for col,values in zip(st.columns(3),[('Total incidents',total,'All records','▤'),('Resolved',resolved,'Completed incidents','✓'),('Resolution rate',f'{resolved/total:.0%}' if total else '—','Resolved / total','%')]):
            with col: metric(*values)
        a,b=st.columns(2)
        with a: distribution(report)
        with b: status_chart({s:sum(r['status']==s for r in rows) for s in STATUS})
        st.subheader('Category breakdown')
        if report:
            frame=pd.DataFrame(report); frame['total']=pd.to_numeric(frame['total']); frame['resolved']=pd.to_numeric(frame['resolved']); frame['active']=frame['total']-frame['resolved']; frame['resolution_rate']= (100*frame['resolved']/frame['total'].replace(0,float('nan'))).round(1)
            st.dataframe(
                frame.rename(columns={
                    'category': 'Category', 'total': 'Total', 'resolved': 'Resolved',
                    'active': 'Active', 'resolution_rate': 'Resolution rate (%)',
                }),
                hide_index=True, width='stretch', placeholder='N/A',
            )
            export(frame.to_dict('records'),'report')
        else: st.info('No category data available.')
except mysql.connector.Error as exc:
    st.error(f'Database connection or query failed (MySQL error {exc.errno}). Check the running server and configured credentials.')
