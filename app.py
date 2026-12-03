import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from urllib.request import urlopen, Request

st.set_page_config(page_title="Executive BI | Retail Performance", page_icon="📊", layout="wide")
st.markdown("""<style>.stApp{background:radial-gradient(circle at 15% 0%,#182b4d 0,#0b1324 48%,#080f1d 100%);color:#e8eefc}[data-testid=stSidebar]{background:#101b30;border-right:1px solid #243653}[data-testid=stMetric]{background:linear-gradient(145deg,#172744,#101b30);padding:16px 18px;border:1px solid #294365;border-radius:14px}h1,h2,h3{color:#f2f6ff}.block-container{padding-top:2rem}</style>""",unsafe_allow_html=True)
st.title("📊 Executive Retail Performance Dashboard")
st.caption("Sample Superstore • Executive view of revenue, profitability, product mix and regional performance")
DATA_DIR=Path(__file__).resolve().parent/'data'; DATA_PATH=DATA_DIR/'superstore.csv'
DATA_URL='https://raw.githubusercontent.com/StephDacu/Superstore-Dataset/main/SampleSuperstore.csv'
def ensure_dataset():
 DATA_DIR.mkdir(parents=True,exist_ok=True)
 if not DATA_PATH.exists() or DATA_PATH.stat().st_size<1000:
  try:
   req=Request(DATA_URL,headers={'User-Agent':'Mozilla/5.0'})
   with urlopen(req,timeout=30) as response: DATA_PATH.write_bytes(response.read())
  except Exception as exc:
   st.error('Dataset download failed. Check your internet connection and refresh the app.')
   st.caption(f'Technical detail: {exc}'); st.stop()
@st.cache_data(show_spinner='Loading and cleaning retail dataset...')
def load_data(path_string,modified_time):
 df=pd.read_csv(path_string,encoding='latin1'); df.columns=[c.strip() for c in df.columns]
 required={'Sales','Profit','Quantity','Discount','Region','Category','Sub-Category','Segment','Ship Mode'}
 missing=required-set(df.columns)
 if missing: raise ValueError('Missing columns: '+', '.join(sorted(missing)))
 for col in ['Sales','Profit','Quantity','Discount']: df[col]=pd.to_numeric(df[col],errors='coerce')
 df=df.dropna(subset=['Sales','Profit','Quantity','Discount','Region','Category'])
 if 'Order Date' in df.columns:
  df['Order Date']=pd.to_datetime(df['Order Date'],errors='coerce'); df=df.dropna(subset=['Order Date'])
  df['Year']=df['Order Date'].dt.year; df['Month']=df['Order Date'].dt.to_period('M').dt.to_timestamp()
 else: df['Year']='All years'; df['Month']=pd.NaT
 df['Profit Margin']=np.where(df['Sales']!=0,df['Profit']/df['Sales']*100,0)
 return df
ensure_dataset()
try: data=load_data(str(DATA_PATH),DATA_PATH.stat().st_mtime)
except Exception as exc: st.error(f'Could not read dataset: {exc}'); st.stop()
st.sidebar.header('🎛️ Dashboard Filters')
regions=sorted(data.Region.dropna().unique().tolist()); categories=sorted(data.Category.dropna().unique().tolist()); segments=sorted(data.Segment.dropna().unique().tolist())
r=st.sidebar.multiselect('Region',regions,default=regions); c=st.sidebar.multiselect('Category',categories,default=categories); s=st.sidebar.multiselect('Customer Segment',segments,default=segments)
years=sorted(data.Year.dropna().unique().tolist()); y=st.sidebar.multiselect('Order Year',years,default=years)
f=data[data.Region.isin(r)&data.Category.isin(c)&data.Segment.isin(s)]
if y: f=f[f.Year.isin(y)]
st.sidebar.divider(); st.sidebar.caption(f'Source rows: {len(data):,} | Filtered rows: {len(f):,}')
if st.sidebar.button('Reset filters',use_container_width=True): st.rerun()
if f.empty: st.warning('No records match the selected filters. Select at least one value in each filter.'); st.stop()
sales=f.Sales.sum(); profit=f.Profit.sum(); orders=f['Order ID'].nunique() if 'Order ID' in f else len(f); customers=f['Customer ID'].nunique() if 'Customer ID' in f else 0; margin=profit/sales*100 if sales else 0
st.subheader('Executive Snapshot'); a,b,d,e,g=st.columns(5)
a.metric('Total Sales',f'${sales:,.0f}'); b.metric('Total Profit',f'${profit:,.0f}'); d.metric('Profit Margin',f'{margin:.1f}%'); e.metric('Orders',f'{orders:,.0f}'); g.metric('Customers',f'{customers:,.0f}')
st.subheader('💡 Automated Business Insights')
cp=f.groupby('Category').Profit.sum().sort_values(); rs=f.groupby('Region').Sales.sum().sort_values(ascending=False)
if len(cp):
 weak=cp.index[0]
 if cp.iloc[0]<0: st.warning(f'{weak} is currently loss-making, with net profit of ${cp.iloc[0]:,.0f}. Review discounting and product-level costs.')
 else: st.info(f'{weak} is the lowest profit contributor (${cp.iloc[0]:,.0f}); investigate its margin drivers.')
if len(rs): st.success(f'{rs.index[0]} is the sales leader in this filtered view (${rs.iloc[0]:,.0f}).')
corr=f[['Discount','Profit']].corr().iloc[0,1] if len(f)>1 else np.nan
if pd.notna(corr): st.markdown(f'- Discount/profit correlation: **{corr:.2f}**. This indicates association, not causation.')
st.subheader('Performance Analysis'); left,right=st.columns(2)
with left:
 if f.Month.notna().any():
  trend=f.groupby('Month',as_index=False).agg(Sales=('Sales','sum'),Profit=('Profit','sum'))
  fig=px.line(trend,x='Month',y=['Sales','Profit'],markers=True,title='Monthly Sales & Profit Trend',color_discrete_sequence=['#42a5f5','#36cfc9']); fig.update_layout(legend_title_text='',hovermode='x unified'); st.plotly_chart(fig,use_container_width=True)
 else: st.info('Order Date is unavailable; trend chart cannot be displayed.')
with right:
 cat=f.groupby('Category',as_index=False).agg(Sales=('Sales','sum'),Profit=('Profit','sum'))
 st.plotly_chart(px.bar(cat,x='Category',y=['Sales','Profit'],barmode='group',title='Sales vs Profit by Category',color_discrete_sequence=['#42a5f5','#36cfc9']),use_container_width=True)
left,right=st.columns(2)
with left:
 reg=f.groupby('Region',as_index=False).agg(Sales=('Sales','sum'),Profit=('Profit','sum'))
 st.plotly_chart(px.bar(reg.sort_values('Sales'),x='Sales',y='Region',orientation='h',color='Profit',color_continuous_scale='Teal',title='Regional Performance'),use_container_width=True)
with right:
 st.plotly_chart(px.scatter(f,x='Discount',y='Profit',size='Sales',color='Category',hover_data=['Sub-Category','Region','Segment'],title='Discount vs Profit Relationship',opacity=.65),use_container_width=True)
st.subheader('Product Drilldown')
sub=f.groupby(['Category','Sub-Category'],as_index=False).agg(Sales=('Sales','sum'),Profit=('Profit','sum'),Quantity=('Quantity','sum'))
st.plotly_chart(px.treemap(sub,path=['Category','Sub-Category'],values='Sales',color='Profit',color_continuous_scale='RdYlGn',title='Sales Mix & Profitability by Sub-Category'),use_container_width=True)
st.subheader('Filtered Data'); st.caption('Download the records matching the active sidebar filters.')
st.download_button('⬇️ Download filtered CSV',f.to_csv(index=False).encode('utf-8-sig'),'filtered_superstore_data.csv','text/csv')
with st.expander('Preview filtered records'): st.dataframe(f.head(100),use_container_width=True)
st.caption('Source: public Sample Superstore educational dataset. Currency values are shown in USD as represented by the source dataset.')
