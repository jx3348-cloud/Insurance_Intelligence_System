from pathlib import Path
from datetime import date, datetime
import json

import altair as alt
import pandas as pd
import streamlit as st
from sqlalchemy import select, func
from sqlalchemy.exc import SQLAlchemyError

from db import SessionLocal
from models import (
    Customer, Contract, ContractBenefit, BenefitCoverage,
    CDCHealth, MLModelPerformance, NLPResearchTopic, HealthDocument,
    RegionalRiskPrediction,
)
from insurance_service import (
    add_customer, update_customer, get_available_benefits,
    assign_benefit, end_coverage,
)
from nlp_service import analyze_document
from document_processor import calculate_hash

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / 'data_lake' / 'raw'
ANALYTICS_DIR = BASE_DIR / 'data_lake' / 'analytics'
RAW_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title='Insurance Intelligence System', page_icon='📊', layout='wide')
st.markdown('''<style>
[data-testid="stMetric"] {background:rgba(120,140,160,.08);border:1px solid rgba(120,140,160,.25);border-radius:12px;padding:18px;}
[data-testid="stMetricValue"] {font-weight:600;}
.block-container {padding-top:3rem;padding-bottom:2rem;}
</style>''', unsafe_allow_html=True)


def query_dataframe(stmt):
    with SessionLocal() as session:
        result = session.execute(stmt)
        return pd.DataFrame(result.fetchall(), columns=list(result.keys()))


def count_records(model):
    with SessionLocal() as session:
        return session.scalar(select(func.count()).select_from(model))


def format_missing_values(df):
    df = df.copy()
    for col in df.columns:
        if df[col].isna().any():
            df[col] = df[col].astype('string').fillna('Not specified')
    return df


def get_regional_predictions():
    stmt = select(
        RegionalRiskPrediction.year, RegionalRiskPrediction.locationid,
        CDCHealth.locationname, RegionalRiskPrediction.actual_diabetes_pct,
        RegionalRiskPrediction.linear_prediction, RegionalRiskPrediction.rf_prediction,
        RegionalRiskPrediction.risk_level, RegionalRiskPrediction.prediction_date,
    ).select_from(RegionalRiskPrediction).join(
        CDCHealth,
        (RegionalRiskPrediction.year == CDCHealth.year) &
        (RegionalRiskPrediction.locationid == CDCHealth.locationid),
    ).order_by(RegionalRiskPrediction.rf_prediction.desc())
    df = query_dataframe(stmt)
    for col in ['actual_diabetes_pct', 'linear_prediction', 'rf_prediction']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df


def customer_records():
    return query_dataframe(select(
        Customer.customerid, Customer.preferredlanguage,
        Customer.startdate, Customer.enddate,
    ).order_by(Customer.customerid))


def coverage_records(customer_id=None):
    stmt = select(
        BenefitCoverage.customerid, BenefitCoverage.benefitid,
        Contract.contractnumber, Contract.planname, ContractBenefit.ridername,
        BenefitCoverage.coveragestartdate, BenefitCoverage.coverageenddate,
    ).select_from(BenefitCoverage).join(
        ContractBenefit, BenefitCoverage.benefitid == ContractBenefit.benefitid,
    ).join(Contract, ContractBenefit.contractid == Contract.contractid)
    if customer_id is not None:
        stmt = stmt.where(BenefitCoverage.customerid == customer_id)
    return query_dataframe(stmt.order_by(BenefitCoverage.customerid, BenefitCoverage.coveragestartdate))


def execute_operation(operation, message, *args):
    try:
        result = operation(*args)
    except ValueError as exc:
        st.error(str(exc))
    except SQLAlchemyError:
        st.error('Database operation failed. No changes were committed. Check database constraints and connectivity.')
    else:
        st.session_state['operation_message'] = message(result) if callable(message) else message
        st.rerun()


st.sidebar.title('Insurance Intelligence')
st.sidebar.caption('Integrated Analytics & Decision Support')
page = st.sidebar.radio('Navigation', [
    'Overview', 'Regional Health Analytics', 'Insurance Management',
    'NLP Research Analysis', 'Data Pipeline',
])
st.sidebar.divider()
st.sidebar.caption('Enterprise Analytics Platform | v1.0')

if page == 'Overview':
    st.title('Insurance Intelligence Dashboard')
    st.write('An integrated platform for insurance operations, regional health assessment and automated research intelligence.')
    cols = st.columns(4)
    for col, label, model in zip(cols, ['Customers', 'Insurance Contracts', 'Regional Predictions', 'Research Topics'],
                                 [Customer, Contract, RegionalRiskPrediction, NLPResearchTopic]):
        col.metric(label, f'{count_records(model):,}')
    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader('Regional Risk Distribution')
        df = get_regional_predictions()
        if not df.empty:
            counts = df['risk_level'].value_counts().reindex(['Low','Medium','High'], fill_value=0).rename_axis('Risk Level').reset_index(name='Regional Records')
            chart = alt.Chart(counts).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
                x=alt.X('Risk Level:N', sort=['Low','Medium','High'], axis=alt.Axis(labelAngle=0)),
                y='Regional Records:Q',
                color=alt.Color('Risk Level:N', scale=alt.Scale(domain=['Low','Medium','High'], range=['#2EAD89','#E5B454','#D96B6B']), legend=None),
                tooltip=['Risk Level','Regional Records'],
            ).properties(height=320)
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info('No prediction records available.')
    with right:
        st.subheader('Model Performance')
        perf = query_dataframe(select(MLModelPerformance.model_name, MLModelPerformance.r2, MLModelPerformance.mae, MLModelPerformance.rmse))
        perf.columns = ['Model','R²','MAE','RMSE']
        for col in ['R²','MAE','RMSE']:
            perf[col] = pd.to_numeric(perf[col], errors='coerce')
        st.dataframe(perf, use_container_width=True, hide_index=True)
        st.caption('Historical model evaluation metrics.')
    st.divider()
    st.subheader('Platform Capabilities')
    for col, title, description in zip(st.columns(3), ['Health Analytics','Insurance Operations','Research Intelligence'], [
        'Explore regional diabetes prevalence estimates.',
        'Register customers, manage benefit coverage and review contracts.',
        'Extract research themes through automated NLP pipelines.',
    ]):
        col.markdown('### ' + title)
        col.write(description)
    st.info('Population-level decision support only. Regional estimates are not individual medical assessments.')

elif page == 'Regional Health Analytics':
    st.title('Regional Health Analytics')
    st.caption('Machine learning estimates of regional diabetes prevalence.')
    if st.button('Refresh Regional Predictions'):
        try:
            from prediction_service import update_regional_predictions
            with st.spinner('Updating predictions...'):
                count = update_regional_predictions()
            st.success(f'{count:,} records inserted or updated.')
        except Exception:
            st.error('Prediction update failed. Check the model files and database connection.')
    df = get_regional_predictions()
    if df.empty:
        st.warning('No prediction records available.')
    else:
        c1,c2,c3 = st.columns(3)
        c1.metric('Regional Records', f'{len(df):,}')
        c2.metric('Average Observed Prevalence', f"{df['actual_diabetes_pct'].mean():.2f}%")
        c3.metric('Average Estimated Prevalence', f"{df['rf_prediction'].mean():.2f}%")
        left,right = st.columns(2)
        risks = left.multiselect('Regional Risk Level', ['Low','Medium','High'], default=['Low','Medium','High'])
        year = right.selectbox('Data Year', sorted(df['year'].unique(), reverse=True))
        search = st.text_input('Search Location', placeholder='Enter a city or location...')
        filtered = df[df['risk_level'].isin(risks) & (df['year'] == year)].copy()
        if search.strip():
            filtered = filtered[filtered['locationname'].str.contains(search.strip(), case=False, na=False, regex=False)].copy()
        display = filtered.rename(columns={
            'year':'Year','locationid':'Location ID','locationname':'Location',
            'actual_diabetes_pct':'Observed Prevalence (%)','linear_prediction':'Linear Regression (%)',
            'rf_prediction':'Random Forest (%)','risk_level':'Risk Level','prediction_date':'Last Updated',
        })
        st.subheader('Regional Prediction Results')
        st.dataframe(display, use_container_width=True, hide_index=True)
        st.caption(f'Showing {len(filtered):,} records.')
        if not filtered.empty:
            st.subheader('Top 10 Regional Estimates')
            top = filtered.head(10).copy()
            top['Region'] = top['locationname'].fillna('Unknown') + ' (' + top['locationid'].astype(str) + ')'
            chart_data = top.melt(id_vars=['Region'], value_vars=['actual_diabetes_pct','linear_prediction','rf_prediction'], var_name='Model', value_name='Prevalence')
            chart_data['Model'] = chart_data['Model'].replace({'actual_diabetes_pct':'Observed','linear_prediction':'Linear Regression','rf_prediction':'Random Forest'})
            chart = alt.Chart(chart_data).mark_bar().encode(
                x=alt.X('Region:N', sort=top['Region'].tolist(), axis=alt.Axis(labelAngle=-35)),
                xOffset='Model:N', y=alt.Y('Prevalence:Q', title='Diabetes Prevalence (%)'),
                color=alt.Color('Model:N', scale=alt.Scale(domain=['Observed','Linear Regression','Random Forest'],range=['#94A3B8','#60A5FA','#2EAD89'])),
                tooltip=['Region','Model',alt.Tooltip('Prevalence:Q',format='.2f')],
            ).properties(height=350)
            st.altair_chart(chart, use_container_width=True)
        st.download_button('Download Filtered Results', display.to_csv(index=False), 'regional_predictions.csv', 'text/csv')
    st.info('Illustrative regional risk categories must not be used for individual insurance eligibility or premiums.')

elif page == 'Insurance Management':
    st.title('Insurance Management')
    st.write('Manage customer records, insurance contracts and benefit coverage.')
    if 'operation_message' in st.session_state:
        st.success(st.session_state.pop('operation_message'))
    customers = customer_records()
    customer_ids = [int(x) for x in customers['customerid'].tolist()]
    c1,c2,c3 = st.columns(3)
    c1.metric('Total Customers',len(customers))
    c2.metric('Insurance Contracts',count_records(Contract))
    c3.metric('Benefit Coverage Records',count_records(BenefitCoverage))
    st.divider()
    customer_tab, contract_tab, coverage_tab = st.tabs(['Customers','Insurance Contracts','Benefit Coverage'])
    with customer_tab:
        st.subheader('Customer Records')
        search_id = st.text_input('Search by Customer ID')
        display = customers.copy()
        if search_id.strip():
            display = display[display['customerid'].astype(str).str.contains(search_id.strip(), regex=False)]
        display.columns = ['Customer ID','Preferred Language','Start Date','End Date']
        st.dataframe(format_missing_values(display), use_container_width=True, hide_index=True)
        st.caption(f'Showing {len(display)} customer records. Sensitive personal information is excluded from the table.')
        with st.expander('Register Customer'):
            with st.form('register_customer'):
                st.caption('Customer ID is assigned automatically by the database.')
                first = st.text_input('First Name', max_chars=100)
                last = st.text_input('Last Name', max_chars=100)
                language = st.text_input('Preferred Language', value='English', max_chars=50)
                if st.form_submit_button('Register Customer'):
                    if not first.strip() or not last.strip() or not language.strip():
                        st.warning('Enter a first name, last name and preferred language.')
                    else:
                        execute_operation(add_customer, lambda new_id: f'Customer {new_id} registered successfully.', first, last, language.strip())
        with st.expander('Update Customer'):
            if not customer_ids:
                st.info('Register a customer first.')
            else:
                update_id = st.selectbox('Select Customer ID', customer_ids, key='update_customer_id')
                old_language = customers.loc[customers['customerid']==update_id,'preferredlanguage'].iloc[0]
                with st.form(f'update_customer_{update_id}'):
                    new_language = st.text_input('New Preferred Language', value='' if pd.isna(old_language) else str(old_language), max_chars=50)
                    if st.form_submit_button('Save Customer Changes'):
                        if not new_language.strip():
                            st.warning('Enter a preferred language.')
                        else:
                            execute_operation(update_customer, f'Customer {update_id} updated successfully.', update_id, new_language.strip())
    with contract_tab:
        st.subheader('Insurance Contracts')
        contracts = query_dataframe(select(
            Contract.contractid, Contract.contractnumber, Contract.lineofbusiness,
            Contract.seriesname, Contract.planname, Contract.activitystatus,
            Contract.coveragetype, Contract.billingmethod,
        ).order_by(Contract.contractid))
        contracts.columns = ['Contract ID','Contract Number','Line of Business','Series Name','Plan Name','Activity Status','Coverage Type','Billing Method']
        st.dataframe(format_missing_values(contracts), use_container_width=True, hide_index=True)
    with coverage_tab:
        st.subheader('Customer Benefit Coverage')
        selected = st.selectbox('Filter by Customer', [None]+customer_ids, format_func=lambda x:'All Customers' if x is None else str(x))
        coverage = coverage_records(selected)
        display = coverage.copy()
        display.columns = ['Customer ID','Benefit ID','Contract Number','Insurance Plan','Benefit','Coverage Start','Coverage End']
        st.dataframe(format_missing_values(display), use_container_width=True, hide_index=True)
        st.caption(f'Showing {len(display)} coverage records.')
        benefits = {int(row.benefitid):row.ridername for row in get_available_benefits()}
        with st.expander('Assign Benefit Coverage'):
            if not customer_ids or not benefits:
                st.info('A customer and an existing insurance benefit are required.')
            else:
                with st.form('assign_benefit'):
                    cid = st.selectbox('Customer ID',customer_ids,key='assign_customer')
                    bid = st.selectbox('Insurance Benefit',list(benefits),format_func=lambda x:f'{x} - {benefits[x]}')
                    start = st.date_input('Coverage Start Date',value=date.today())
                    if st.form_submit_button('Assign Benefit'):
                        execute_operation(assign_benefit, f'Benefit {bid} assigned to customer {cid}.', cid,bid,start)
        with st.expander('End Benefit Coverage'):
            active = coverage[coverage['coverageenddate'].isna()]
            if active.empty:
                st.info('No open-ended coverage records in the current selection.')
            else:
                options = [(int(row.customerid),int(row.benefitid),row.coveragestartdate) for row in active.itertuples(index=False)]
                record = st.selectbox('Select Coverage',options,format_func=lambda x:f'Customer {x[0]} | Benefit {x[1]} | Start {x[2]}')
                with st.form('end_coverage'):
                    end = st.date_input('Coverage End Date', value=max(date.today(),record[2]), min_value=record[2])
                    confirmed = st.checkbox('Confirm coverage end date')
                    if st.form_submit_button('End Coverage'):
                        if not confirmed:
                            st.warning('Confirm the coverage end date first.')
                        else:
                            execute_operation(end_coverage,'Coverage end date saved successfully.',record[0],record[1],record[2],end)
    st.caption('Demonstration workflow. Individual eligibility and pricing are not determined by regional health estimates.')

elif page == 'NLP Research Analysis':
    st.title('NLP Research Intelligence')
    st.write('Discover research themes extracted automatically from unstructured healthcare documents.')
    topics = query_dataframe(select(NLPResearchTopic.topic_id,NLPResearchTopic.topic_name,NLPResearchTopic.keywords).order_by(NLPResearchTopic.topic_id))
    c1,c2 = st.columns(2)
    c1.metric('Available Research Topics',len(topics))
    c2.metric('Topic Modeling Method','NMF')
    st.divider()
    for row in topics.itertuples(index=False):
        with st.expander(f'Topic {row.topic_id}: {row.topic_name}'):
            st.write(row.keywords)
    st.subheader('Analyze Custom Text')
    user_text = st.text_area('Healthcare research text',height=180)
    if st.button('Analyze Text'):
        if not user_text.strip():
            st.warning('Please enter some text.')
        else:
            try:
                with st.spinner('Analyzing document...'):
                    result = analyze_document(user_text)
                st.success('Text analysis completed.')
                c1,c2 = st.columns(2)
                c1.metric('Dominant Topic',result['topic_id'])
                c2.metric('Relative Topic Weight',f"{result['topic_weight']:.2%}")
                st.write('**Topic:**',result['topic_name'])
                st.write('**Keywords:**',result['keywords'])
                st.progress(min(1.0,max(0.0,float(result['topic_weight']))))
                st.caption('Relative topic weight is not a confidence probability.')
            except ValueError as exc:
                st.warning(str(exc))
            except Exception:
                st.error('Analysis unavailable. Check model files and pipeline status.')

elif page == 'Data Pipeline':
    st.title('Automated Data Pipeline')
    st.write('Manage unstructured data sources and monitor automated NLP retraining.')
    if st.button('Refresh Pipeline Status'):
        st.rerun()
    if 'upload_message' in st.session_state:
        st.success(st.session_state.pop('upload_message'))
    state_file = ANALYTICS_DIR / 'pipeline_state.json'
    log_file = ANALYTICS_DIR / 'pipeline.log'
    files = sorted(p for p in RAW_DIR.rglob('*') if p.is_file() and p.suffix.lower() in ['.pdf','.txt'])
    state = {}
    if state_file.exists():
        try:
            state = json.loads(state_file.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            st.warning('Pipeline state temporarily unavailable.')
    c1,c2 = st.columns(2)
    c1.metric('Source Documents',len(files))
    c2.metric('Last Successful Pipeline Run',state.get('last_successful_run','Not available')[:19].replace('T',' '))
    st.subheader('Local Data Lake')
    records = []
    for file in files:
        path = file.relative_to(RAW_DIR).as_posix()
        try:
            status = 'Processed' if state.get('files',{}).get(path)==calculate_hash(file) else 'Pending'
            records.append({'Document':path,'Size (KB)':round(file.stat().st_size/1024,2),'Last Modified':datetime.fromtimestamp(file.stat().st_mtime),'Processing Status':status})
        except OSError:
            records.append({'Document':path,'Processing Status':'Unavailable'})
    if records:
        st.dataframe(pd.DataFrame(records),use_container_width=True,hide_index=True)
    else:
        st.info('No source documents available.')
    st.divider()
    st.subheader('Upload Research Document')
    uploaded = st.file_uploader('Upload a PDF or TXT document',type=['pdf','txt'])
    if uploaded is not None and st.button('Save to Data Lake'):
        name = Path(uploaded.name).name
        dest = RAW_DIR / name
        if dest.exists():
            st.warning('A document with this name already exists.')
        elif not uploaded.size:
            st.warning('Empty documents are not supported.')
        else:
            temp = dest.with_suffix(dest.suffix+'.tmp')
            try:
                temp.write_bytes(uploaded.getbuffer())
                temp.replace(dest)
                st.session_state['upload_message'] = 'Document saved. The running pipeline monitor will detect it.'
                st.rerun()
            except OSError:
                st.error('Document could not be saved.')
    st.info('Keep the pipeline monitor running for automatic retraining. Pending documents are not yet confirmed as processed.')
    st.divider()
    st.subheader('Registered Research Documents')
    documents = query_dataframe(select(
        HealthDocument.documentid, HealthDocument.documenttitle,
        HealthDocument.datasource, HealthDocument.documenttype,
        HealthDocument.lastupdated, HealthDocument.blobpath,
        HealthDocument.topic,
    ).order_by(HealthDocument.documentid))
    documents.columns = ['Document ID', 'Title', 'Source', 'Type',
                         'Last Updated', 'Storage Path', 'Research Topic']
    if not documents.empty:
        current_paths = {'data_lake/raw/' + f.relative_to(RAW_DIR).as_posix() for f in files}
        documents['Availability'] = documents['Storage Path'].map(
            lambda path: ('Present locally' if path in current_paths else
                          'Missing locally' if str(path).startswith('data_lake/raw/') else
                          'Historical / external'))
    st.dataframe(format_missing_values(documents), use_container_width=True, hide_index=True)
    st.caption('Historical records are retained. Local availability does not imply successful processing; see the status above.')
    st.subheader('Pipeline Execution Log')
    if log_file.exists():
        st.code('\n'.join(log_file.read_text(encoding='utf-8',errors='replace').splitlines()[-40:]),language=None)
    else:
        st.warning('No pipeline logs available.')

st.divider()
st.caption('Insurance Intelligence System | Enterprise Analytics Platform | v1.0')
