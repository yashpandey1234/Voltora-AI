import os
from urllib.parse import quote
import uuid
from pathlib import Path
import pandas as pd
import streamlit as st
from api_client import call, reading_path, BASE

st.set_page_config(page_title="MeterMind AI", page_icon="⚡", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1400px; padding-top: 2rem;}
[data-testid="stMetric"] {background:white; border:1px solid #dce5ef; border-radius:16px; padding:18px;}
[data-testid="stSidebar"] {background:#14243a;}
[data-testid="stSidebar"] :is(h1,h2,h3,p,label,span) {color:#e2e8f0;}
[data-testid="stSidebar"] [data-testid="stAlert"] p {color:#14243a;}
[data-testid="stSidebar"] button p {color:#14243a;}
.stButton button {border-radius:10px;}
</style>""", unsafe_allow_html=True)
CATS = ["domestic","commercial","agricultural"]
for k,v in {"token":None,"role":None,"account":None,"chat":[],"held":None}.items():
    st.session_state.setdefault(k,v)

def api(method,path,**kw):
    result = call(method,path,st.session_state.token,**kw)
    return {"deleted": True} if method == "DELETE" and result is None else result

def attempt(method,path,**kw):
    try:
        with st.spinner("Contacting MeterMind backend..."):
            return api(method,path,**kw)
    except RuntimeError as exc:
        st.error(str(exc))
        return None

@st.cache_data
def load_screening_data(path):
    return pd.read_csv(path)

def bill(r):
    if not r: return
    st.success("Billable reading") if r["is_billable"] else st.warning("Reading refused by billing rules")
    a,b,c = st.columns(3)
    a.metric("Units consumed",f'{r["units_consumed"]:,.1f} kWh')
    b.metric("Energy charge",f'₹{r["energy_charge_inr"]:,.2f}')
    c.metric("Net bill",f'₹{r["net_bill_inr"]:,.2f}')
    st.caption(f'Reading ID: {r["reading_id"]} | Fixed charge: ₹{r["fixed_charge_inr"]:,.2f}')
    if r["refusal_reasons"]: st.write(r["refusal_reasons"])

def reading_form(prefix="new"):
    a,b,c=st.columns(3)
    account=a.text_input("Account number",st.session_state.account or "ACC10000000", key=prefix+"_68")
    meter=b.text_input("Meter serial","MTR-AB-100000", key=prefix+"_123")
    period=c.text_input("Billing period","2026-06", key=prefix+"_179")
    category=a.selectbox("Category",CATS, key=prefix+"_233")
    load=b.number_input("Sanctioned load (kW)",0.01,500.0,5.0, key=prefix+"_271")
    days=c.number_input("Cycle days",26,36,30, key=prefix+"_334")
    prev=a.number_input("Previous reading",0.0,99999.9,1000.0, key=prefix+"_381")
    curr=b.number_input("Current reading",0.0,99999.9,1250.0, key=prefix+"_444")
    kind=c.selectbox("Read type",["actual","estimated","locked"], key=prefix+"_506")
    date=st.date_input("Read date", key=prefix+"_572")
    return dict(account_number=account,meter_serial=meter,billing_period=period,
        consumer_category=category,sanctioned_load_kw=load,cycle_days=days,
        previous_reading=prev,current_reading=curr,read_type=kind,read_date=str(date))

with st.sidebar:
    st.title("⚡ MeterMind AI")
    st.caption("UTILITY INTELLIGENCE / WORKSPACE")
    try:
        health=call("GET","/health")
        st.success("Backend online" if health.get("status")=="up" else "Backend status unknown")
    except RuntimeError:
        st.error("Backend offline")
    st.caption(BASE)
    if st.session_state.token:
        st.write(st.session_state.account)
        st.caption(st.session_state.role.upper())
        if st.button("Sign out"):
            st.session_state.clear()
            st.rerun()

if not st.session_state.token:
    st.title("Electricity intelligence, unified.")
    st.write("Billing • ML exception screening • AI-assisted tariff support")
    login,register=st.tabs(["Sign in","Create demo account"])
    with login:
        with st.form("login"):
            role=st.selectbox("Sign in as",["consumer","inspector"])
            account=st.text_input("Account number","ACC10000000")
            password=st.text_input("Password",type="password")
            if st.form_submit_button("Sign in",type="primary"):
                r=attempt("POST","/accounts/login",json={"account_number":account,"password":password})
                if r and r["role"] != role:
                    st.error("Account role does not match selected workspace.")
                elif r:
                    st.session_state.update(token=r["access_token"],role=r["role"],account=account.strip().upper())
                    st.rerun()
    with register:
        st.warning("Local demo only. Do not use real customer details.")
        with st.form("register"):
            role=st.selectbox("Register as",["consumer","inspector"])
            account=st.text_input("Demo account","ACC10000001")
            email=st.text_input("Demo email","demo@example.com")
            password=st.text_input("Demo password",type="password")
            code=st.text_input("Inspector invitation code (inspectors only)",type="password")
            if st.form_submit_button("Create account"):
                if attempt("POST","/accounts",json=dict(account_number=account,email_address=email,password=password,role=role,inspector_code=code)):
                    st.success("Account created. Sign in using your demo credentials.")
    st.stop()

pages=["Overview","Meter readings","ML screening","AI assistant"]
if st.session_state.role=="inspector": pages.extend(["Case management", "Assistant approvals"])
page=st.sidebar.radio("Navigation",pages)
st.caption(f"{st.session_state.role.upper()} WORKSPACE")
st.title(("Inspector command center" if st.session_state.role=="inspector" else "Consumer dashboard") if page=="Overview" else page)
if page == "Overview":
    if st.button("Check system health"):
        st.json(attempt("GET", "/health"))
if page=="Overview":
    st.caption("Live reading repository • current page analytics")
    a,b,c=st.columns(3)
    category=a.selectbox("Category",["All"]+CATS)
    number=b.number_input("Page",1,value=1)
    size=c.selectbox("Page size",[20,50,100,200])
    params=dict(page=number,page_size=size)
    if category!="All": params["consumer_category"]=category
    r=attempt("GET","/readings",params=params)
    if r:
        df=pd.DataFrame(r["readings"])
        if st.session_state.role=="consumer" and not df.empty:
            df=df[df["account_number"]==st.session_state.account]
        a,b,c,d=st.columns(4)
        a.metric("Matching records",r["total"] if st.session_state.role=="inspector" else len(df))
        b.metric("Records on page",len(df))
        c.metric("Billable on page",int(df["is_billable"].sum()) if len(df) else 0)
        d.metric("Page bill total",f'₹{df["net_bill_inr"].sum():,.2f}' if len(df) else "₹0")
        if len(df):
            a,b=st.columns(2)
            with a:
                st.subheader("Consumption by category")
                st.bar_chart(df.groupby("consumer_category")["units_consumed"].sum())
            with b:
                st.subheader("Billing by category")
                st.bar_chart(df.groupby("consumer_category")["net_bill_inr"].sum())
            st.dataframe(df,use_container_width=True,hide_index=True)
            st.download_button("Export current page",df.to_csv(index=False),"readings.csv","text/csv")
        else: st.info("No readings yet. Submit one in Meter readings.")
elif page=="Meter readings":
    tabs=st.tabs(["Submit reading","Find reading"] + (["Replace reading","Delete reading"] if st.session_state.role=="inspector" else []))
    create,lookup=tabs[:2]
    with create:
        with st.form("reading"):
            payload=reading_form()
            if st.form_submit_button("Submit and calculate bill",type="primary"):
                st.session_state.last_bill=attempt("POST","/readings",json=payload)
        bill(st.session_state.get("last_bill"))
    with lookup:
        identifier=st.text_input("Reading ID")
        if st.button("Find reading") and identifier:
            bill(attempt("GET",reading_path(identifier)))
    if st.session_state.role == "inspector":
        with tabs[2]:
            st.info("Enter the complete replacement record. The lookup API returns billing results, not all original inputs.")
            with st.form("replace"):
                identifier=st.text_input("Reading ID", key="replace_id")
                payload=reading_form("replace")
                confirmed=st.checkbox("I confirm this full replacement")
                if st.form_submit_button("Replace and recalculate"):
                    if identifier.strip() and confirmed:
                        st.session_state.replaced_bill=attempt("PUT",reading_path(identifier),json=payload)
                    else: st.warning("Enter ID and confirm replacement.")
            bill(st.session_state.get("replaced_bill"))
        with tabs[3]:
            with st.form("delete"):
                identifier=st.text_input("Reading ID",key="delete_id")
                confirmed=st.checkbox("Permanently delete this demo reading")
                if st.form_submit_button("Delete reading"):
                    if identifier.strip() and confirmed:
                        if attempt("DELETE",reading_path(identifier)):
                            st.success("Reading deleted (HTTP 204).")
                    else: st.warning("Enter ID and confirm deletion.")
elif page=="ML screening":
    st.caption("Champion model • exception classification • investigation routing")
    path=Path("data/reading_book_predict.csv")
    if not path.exists():
        st.error("Prediction dataset missing. Run from the project root.")
        st.stop()
    df=load_screening_data(str(path))
    fields=["account_number","meter_serial","consumer_category","billing_period","sanctioned_load_kw","cycle_days","previous_reading","current_reading","read_type","read_date","units_consumed","twelve_month_average_units","same_month_last_year_units","consecutive_estimated_reads","days_since_actual_read","neighbourhood_average_units","arrears_inr","payment_defaults_last_year","seal_check_result","meter_make","division","meter_install_date","cycle_end_date"]
    idx=st.selectbox("Select a dataset reading",range(len(df)),format_func=lambda i:f"Row {i+1} • {df.iloc[i]['reading_id']}")
    row=df.iloc[idx][fields].to_dict()
    for k in ["cycle_days","consecutive_estimated_reads","days_since_actual_read","payment_defaults_last_year"]:
        if pd.notna(row[k]) and float(row[k]).is_integer(): row[k]=int(row[k])
    row={k:(None if pd.isna(v) else v) for k,v in row.items()}
    st.dataframe(pd.DataFrame([row]),hide_index=True,use_container_width=True)
    if st.button("Run champion model",type="primary"):
        r=attempt("POST","/screening",json=row)
        if r:
            a,b,c=st.columns(3)
            a.metric("Exception class",r["exception_class"].replace("_"," "))
            b.metric("Model confidence",f'{r["confidence"]:.1%}')
            c.metric("Investigation queue",r["goes_to"])
            st.progress(r["confidence"])
            st.info("Model output is a screening signal, not proof of wrongdoing.")
elif page=="AI assistant":
    a,b=st.columns(2)
    category=a.selectbox("Consumer category",CATS)
    period=b.text_input("Billing period","2026-06")
    for message in st.session_state.chat:
        with st.chat_message(message["role"]):
            st.write(message["text"])
            if message.get("details"):
                with st.expander("Workflow details"): st.json(message["details"])
    if st.session_state.held:
        st.warning("A request is awaiting inspector review.")
        st.code(st.session_state.held)
        st.caption("Copy this thread ID for the inspector approvals workspace.")
        if st.button("Start another request"):
            st.session_state.held=None
            st.rerun()
        if st.session_state.role=="inspector" and st.button("Release held response"):
            r=attempt("POST",f'/assistant/threads/{quote(st.session_state.held,safe="")}/release')
            if r:
                st.session_state.chat.append(dict(role="assistant",text=r["answer"],details=r))
                st.session_state.held=None
                st.rerun()
    question=st.chat_input("Ask about tariffs or utility operations",disabled=bool(st.session_state.held))
    if question:
        st.session_state.chat.append(dict(role="user",text=question))
        r=attempt("POST","/assistant/questions",json=dict(question=question,consumer_category=category,billing_period=period,thread_id=uuid.uuid4().hex))
        if r:
            st.session_state.chat.append(dict(role="assistant",text=r["answer"] or "Request processed.",details=r))
            if r["held"]: st.session_state.held=r["thread_id"]
            st.rerun()
elif page=="Case management":
    st.caption("Inspector-only workflow • server validates transitions")
    st.info("raised → assigned → inspected → regularised / billed_back. Assigned may also close_no_fault; inspected may return to assigned.")
    with st.form("case"):
        identifier=st.text_input("Reading ID")
        status=st.selectbox("Target status",["assigned","inspected","regularised","billed_back","closed_no_fault"])
        if st.form_submit_button("Update case",type="primary"):
            r=attempt("PATCH",reading_path(identifier)+"/status",json=dict(wanted_status=status,noted_by=st.session_state.account))
            if r: st.success(f'{r["from_status"]} → {r["to_status"]}')

elif page=="Assistant approvals":
    st.caption("Inspector review • release an existing held thread")
    st.info("Use the thread ID copied from a held assistant response. The backend has no pending-thread listing endpoint.")
    with st.form("approval"):
        thread=st.text_input("Held thread ID")
        confirmed=st.checkbox("I have reviewed the held request and authorize release")
        if st.form_submit_button("Release assistant thread",type="primary"):
            if thread.strip() and confirmed:
                r=attempt("POST",f"/assistant/threads/{quote(thread.strip(),safe='')}/release")
                if r:
                    st.write(r.get("answer") or "No answer returned")
                    st.json(r)
            else: st.warning("Enter thread ID and confirm review.")
