#!/usr/bin/env python
# coding: utf-8

# # My First Custom Training Notebook

# In[1]:


import pandas as pd


# In[4]:


data = pd.read_csv("gs://udemy-gcvertex-01-custom_container_training/IRIS.csv")


# gs:udemy-gcvertex-01-custom_container_training/IRIS.csv
# https://5df40c0091726f07-dot-us-central1.notebooks.googleusercontent.com/lab/tree/gs%3Audemy-gcvertex-01-custom_container_training/IRIS.csv

# In[9]:


data


# In[7]:


# data

from sklearn.model_selection import train_test_split
array = data.values
X = array[:,0:4] # extract sepal_length, sepal_width, petal_length, petal_width into an array of those values
Y = array[:,4]   # extract the species array for training
# Split the data randomly to train and test datasets. Save 20% for testing
# jfr: presumably the test and training 
X_train, X_test, Y_train, Y_test = train_test_split(X,Y, test_size=0.20,random_state=1)


# In[23]:


X_train
X_train.size
print(f"X: {X.shape}\nY:{Y.shape}\nY_train: {X_train.shape}\nX_test:{X_test.shape}\nY_train: {Y_train.shape}\nY_test{Y_test.shape}")


# In[18]:


from sklearn.svm import SVC
svn = SVC()
svn.fit(X_train,Y_train)


# In[20]:


predictions = svn.predict(X_test)
# Calculate the accuracy
from sklearn.metrics import accuracy_score
accuracy_score(Y_test,predictions)


# # dump the model to google cloud storage
# ## dump local

# In[30]:


import pickle
import logging
pickle_file = 'model.pkl'
pickle_file_dump_path = './' + pickle_file
with open(pickle_file_dump_path, 'wb') as model_file:
    pickle.dump(svn,model_file)




# ## upload to google cloud storage

# In[31]:


from google.cloud import storage
storage_path = "gs://udemy-gcvertex-01-custom_container_training/" + pickle_file
blob = storage.blob.Blob.from_string(storage_path, client=storage.Client())
blob.upload_from_filename(pickle_file_dump_path)
logging.info("model exported to : {}".format(storage_path))


# In[ ]:




