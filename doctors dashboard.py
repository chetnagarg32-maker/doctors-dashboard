#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
import sqlite3

BASE_DIR=os.path.dirname(os.path.abspath(__file__))
path= os.path.join(BASE_DIR,"hims (1).db")

print(os.path.exists(path))

if not os.path.exists(path):
  raise fileNotFoundError("database file not found!")

print(os.path.getsize(path))

conn=sqlite3.connect(path)
cur=conn.cursor()

cur.execute("PRAGMA integrity_check")
print(cur.fetchall())


#  # EDA [exploratory data analysis]

# In[ ]:





# In[ ]:


import pandas as pd
import numpy as np
import plotly.express as px
import sqlite3 as sql


# In[ ]:


conn= sql.connect('hims (1).db') #connecting database file where data is stored 


# In[11]:


cur= conn.cursor() # creating cursor to execute sql querries


# In[12]:


cur.execute('select * from sqlite_master where name not like "sqlite" ;') #executing sql querry


# In[13]:


data= cur.fetchall()


# In[14]:


data


# In[15]:


table_names=[i[1] for i in data]


# In[16]:


table_names


# In[17]:


#get only actual database tables
table_names=pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'",conn
                            ) ['name'].tolist()

#load all tables
dfs=[]
for table in table_names:
    df=pd.read_sql_query(f'SELECT * from {table};',conn)
    dfs.append(df)
print("tables loaded:",table_names)
print("total_dataframe:",len(dfs))


# In[18]:


dfs[0]


# In[19]:


dfs[0].columns


# In[20]:


for df in dfs:
    print("Rows * coloumn = ",df.shape)


# In[21]:


for df in dfs:
    print(df.columns)


# In[22]:


for df in dfs:
    print(df.size)


# In[23]:


for df in dfs:
    print(df.dtypes)


# In[24]:


for df in dfs:
    print("Duplicate rows =",df.duplicated().sum())


# In[25]:


for df in dfs:
    print(df.isnull().sum())


# In[26]:


for df in dfs:
    print(df.describe(include="str"))


# In[27]:


dfs[0].describe().T


# In[28]:


dfs[0].describe(include='str').T


# In[29]:


for df in dfs:
    for col in df.columns:
        if df[col].dtype !="object" and 'id'not in col.lower():
            fig=px.box(df[col])
            fig.show() 
        else:
            if'id'not in col.lower():
                plot_df=df.groupby(col).agg({'patient_id':'nunique'}).reset_index()
                fig=px.bar(plot_df,x=col,y='patient_id')
                fig.show()


# # dashboard

# In[30]:


# KPI
Total_patients=dfs[0]['patient_id'].nunique()

print("no.of patients=",Total_patients)

avg_age=round(dfs[0]['age'].mean())

print('average age=',avg_age)

insurance_cont=round((dfs[0]['has_insurance'].apply(lambda x : 1 if x=='yes' else 0).mean())*100,2)

print('insurance_contribution=',insurance_cont,"%")

insurance_provider=dfs[0]['insurance_provider'].nunique()

print('total_insurance_provider=',insurance_provider,"companies")

department_count=dfs[0]['department'].nunique()

print('total departments : ',department_count)

doctor_count=dfs[0]['preferred_doctor'].nunique()

print('total doctors: ',doctor_count)

average_symptom_duration=round(dfs[0]['symptom_duration'].apply(lambda x : int("".join([i for i in x if i.isdigit()]))).mean())

print("average_symptom_days:",average_symptom_duration)


# In[31]:


dfs[0].head(1).columns


# In[32]:


cat_cols=['gender','marital_status','area','city','state','symptoms','current_condition',
          'blood_group','allergies','previous_surgery','department']


# In[33]:


for col in cat_cols:
    Gdf=dfs[0].groupby(col).agg({'patient_id':'nunique'}).reset_index()
    Gdf[col]=Gdf[col].str.lower()
    fig=px.bar(Gdf,x=col,y='patient_id',color=col,text='patient_id')
    fig.show()


# # map chart

# In[34]:


map_df=dfs[0].groupby('state').agg({'patient_id':'nunique'}).reset_index()


# In[35]:


import json
import requests
url= "https://raw.githubusercontent.com/geohacker/india/master/state/india_state.geojson"

geojson=requests.get(url).json()


# In[36]:


geojson


# In[ ]:


import plotly.express as px


# In[43]:


fig=px.choropleth(
    map_df,
    geojson=geojson,
    locations='state',
    featureidkey="properties.NAME_1",
    color='patient_id',
    hover_name='state',
    color_continuous_scale='viridis',
)
fig.update_geos(
    fitbounds='locations',
    visible=False
)
fig.update_layout(
    height=300,
    margin=dict(l=0,r=0,t=50,b=0)
)
fig.show()


# In[ ]:




