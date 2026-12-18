#!/usr/bin/env python
# coding: utf-8

# In[187]:


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# In[189]:


df = pd.read_csv(r"C:\Users\sneha\Downloads\amazon_products_sales_data_cleaned.csv")
df.head(2)


# In[190]:


df.info()


# In[191]:


len(df)


# In[192]:


df.isnull().sum()*100/len(df)


# In[193]:


df.duplicated().sum()


# ### Action Item

# In[194]:


df.columns


# In[195]:


df.describe().T


# In[196]:


num_df = df.select_dtypes(include = "number" )
cat_df = df.select_dtypes(exclude = "number" )


# In[197]:


num_df['product_rating'].median()


# In[198]:


for column in num_df.columns:
    num_df[column] = num_df[column].fillna(df[column].median())


# In[199]:


num_df.isnull().sum()


# In[200]:


for column in cat_df:
    mode_value = (cat_df[column].mode().values[0])
    cat_df[column] = cat_df[column].fillna(mode_value)


# In[201]:


cat_df.isnull().sum()


# In[202]:


df=pd.concat([num_df, cat_df], axis=1)
df.head()


# In[203]:


df.isnull().sum()


# In[204]:


df['total_reviews'] = df['total_reviews'].astype(int)
df['purchased_last_month'] = df['purchased_last_month'].astype(int)


# In[205]:


df.info()


# In[206]:


df['delivery_date'] = pd.to_datetime(df['delivery_date'], errors = 'coerce')
df['data_collected_at'] = pd.to_datetime(df['data_collected_at'], errors = 'coerce')


# In[207]:


df.drop(['sustainability_tags'], axis = 1, inplace = True)


# In[208]:


df.head(2)


# ###Feature Engineering

# In[209]:


df['discounted_amount'] = df['original_price']-df['discounted_price']
#data lo una 2 columns ni use chesi new column ni create chesam


# In[210]:


df['estimated_revenue'] = df['discounted_price'] * df['purchased_last_month']


# In[211]:


df['percantage_band'] = pd.cut(df['discount_percentage'],
                              bins = [0, 10, 40, 70, 99],
                              labels = ["Less discount", "Medium discount", "High", "very High"])
#discount arrange 


# Univariate analysis

# categorical column analysis

# In[212]:


df['percantage_band'].value_counts() * 100 / len(df)
#it shows how many products have discount that we arranged order


# ###observations:

# Numerical column

# In[213]:


df['total_reviews'].describe()
# it use to understand complete column


# # ##Bi-variate analysis

# cat vs num

# In[214]:


df[['product_category','purchased_last_month']].head()


# In[215]:


df.groupby(['product_category'])['purchased_last_month'].sum().sort_values(ascending = False)


# In[217]:


df.groupby(['product_category'])['purchased_last_month'].sum().plot(kind = 'bar', figsize = (5,4))
plt.show()
# "plot(kind = 'bar', figsize = (5,2))" - it adject the size of graph


# cat vs cat

# In[218]:


df.columns


# In[219]:


df[['product_category', 'is_sponsored']].head()


# In[220]:


pd.crosstab(index = df['is_sponsored'], columns = df['product_category'] )


# Num vs Num

# In[221]:


df[['product_rating', 'purchased_last_month']].head()


# In[222]:


df[['product_rating', 'purchased_last_month']].corr()

#corr()- corelation


# ### Multi=varient analysis

# In[223]:


df.columns


# In[224]:


df[['product_category','is_sponsored','purchased_last_month']].head(2)


# In[226]:


pd.pivot_table(df, index = ["product_category"],
              columns = ["is_sponsored"],
              values = ["estimated_revenue", "total_reviews"], aggfunc= "median")


# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:




