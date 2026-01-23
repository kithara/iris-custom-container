#!/usr/bin/env python
# coding: utf-8

# # Prebuilt training (TensorFlow)
# 

# In[1]:


import tensorflow
tensorflow.__version__


# In[2]:


from keras.models import Sequential
from keras.layers import Dense
from sklearn.preprocessing import LabelEncoder
from keras.utils import np_utils
from sklearn.model_selection import cross_val_score
from sklearn.model_selection import KFold
import numpy as np
import pandas as pd


# In[3]:


# setup path variables
pickle_file = 'model.pkl'
bucket_path = 'gs://udemy-gcvertex-01-prebuilt_container_training/'
training_file_path = bucket_path + 'IRIS.csv'
pickle_file__path = bucket_path + pickle_file
print(f"training_file: {training_file_path}\npickle_file: {pickle_file__path}")

# get_ipython().system(' gsutil ls "gs://udemy-gcvertex-01-prebuilt_container_training/"')


# In[4]:

# --input_data=gs://udemy-gcvertex-01-prebuilt_container_training/IRIS.csv 
# --model_out=gs://udemy-gcvertex-01-prebuilt_container_training/model_out_args

# let's pass arguments to our model
import argparse
parser = argparse.ArgumentParser()

parser.add_argument(
    '--input_data', 
    type=str
)

parser.add_argument(
    '--model_out', 
    type=str
)

args = parser.parse_args()
arguments = args.__dict__

input_data = arguments['input_data']
model_out = arguments['model_out']

# read from a bucket, not locally
np.random.seed(7)
# from notebook
# df = pd.read_csv(training_file_path)

# use the first argument, -- input_data
df = pd.read_csv(input_data)

X = df.drop(["species"],axis=1)
Y = df['species'].map({'Iris-setosa':0,'Iris-versicolor':1,'Iris-virginica':2})
print(f"X: {X.shape}\nY:{Y.shape}\n")


# In[5]:


X


# In[6]:


Y


# In[8]:


encoder = LabelEncoder()
encoder.fit(Y)
encoded_Y = encoder.transform(Y)
dummy_Y = np_utils.to_categorical(encoded_Y)


# In[9]:


dummy_Y


# In[11]:


# setup the training
model = Sequential()
model.add(Dense(8,input_dim=4, activation='relu'))
model.add(Dense(3, activation='softmax'))
model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])


# In[13]:


# train the model
model.fit(X,dummy_Y, epochs=150,batch_size=5)


# In[16]:


scores = model.evaluate(X,dummy_Y)
print("\n%s: %.2f%%" % (model.metrics_names[1], scores[1]*100))


# In[17]:


predictions = model.predict(X)


# In[18]:


test = np.argmax(predictions, axis=1)
test


# In[19]:


model.save(model_out)


# # How to setup workbench so you see your storage buckets
# 
# ## Application Default Credential
# 
# ADC is used by the workbench. A few days ago I set this up and used my personal account. It expired.   
# I ran some commands:
# `gcloud auth application-default login`
# 
# ## Here is the gemini take on my issue and ADC
# Spot on. Your assessment is 100% accurate. Here is exactly why that happened and why it’s working now:
# 
# ### 1. The "Two Key" System
# 
# You hit the nail on the head regarding the distinction between credentials:
# 
# * **CLI Credentials (`gcloud auth login`):** These only satisfy `gcloud` and `gsutil` commands (the ones you run with a `!` in a notebook).
# * **Application Default Credentials (ADC):** These are what Python libraries (like `pandas`, `gcsfs`, and `google-cloud-storage`) look for. By running `gcloud auth application-default login`, you created the specific JSON file in your profile that these libraries check by default.
# 
# ### 2. The Kernel Restart
# 
# Python libraries often cache the credential object when the interpreter starts. Even if you fixed the file on disk, a running kernel might still be "holding onto" the old, expired token. Restarting the kernel forced Python to look at the disk again and pick up the fresh ADC file you just generated.
# 
# ### 3. The "Personal Account" Factor
# 
# You’re right—using a personal account for ADC on a cloud VM is technically against "best practice" (which dictates using a **Service Account**), but in a development/Workbench environment, it is a very common "get it working" move.
# 
# * **Why it works:** Your personal account likely has `Owner` or `Editor` permissions, which inherit full storage access.
# * **The "Proper" way:** Usually, you'd grant the **Service Account** (the one the VM is "wearing") the `Storage Object User` role. However, if the VM's **Access Scopes** are restricted, even a perfect Service Account setup will fail, whereas a User ADC often bypasses those scope restrictions.
# 
# ### Summary of what happened:
# 
# 1. **Old ADC:** Had an expired token from a few days ago.
# 2. **New ADC:** Created a fresh token linked to your personal identity.
# 3. **Kernel Restart:** Pointed the Python process to that fresh token.
# 
# > [!TIP]
# > **A heads-up for the future:** Those ADC tokens for personal accounts typically expire every **1 to 20 hours** (depending on organization policy). If you see that 401 error again tomorrow, you just need to repeat the `application-default login` command.
# 
# **Would you like me to show you how to check the expiration time of your current token so you aren't caught off guard mid-session?**
# 
# 4/0ASc3gC2zskz9GnwLoscffKFeIuSJhJRqjjZzpxdqFz2xJDq0cuhW-g3HUbqtOqWVGo0CWw
# ## From gemini
# You’re on the right track with IAM, but there are a few nuances to how Vertex AI Workbench "sees" your buckets. It isn't always fully automatic, and the specific permission depends on *how* you want to access the data.
# 
# ### 1. If you don't see your buckets, how do you fix it?
# 
# In the Vertex AI Workbench (JupyterLab) interface, there are two primary ways to make buckets appear:
# 
# * **The "Cloud Storage" Browser:** On the far left sidebar, there is a **Cloud Storage icon** (it looks like a cloud with a bucket). If you click this, it should list buckets in your project. If it's empty, it's usually a permission issue.
# * **Mounting via GCSFuse:** If you want the bucket to act like a local folder (so you can use `os.listdir()` or standard file paths), you often have to **mount** it manually.
# * In the JupyterLab File Browser tab, look for a button that says **"Mount shared storage"**.
# * Alternatively, you can run a terminal command: `gcsfuse bucket-name /path/to/mount`.
# 
# 
# 
# ---
# 
# ### 2. Is the permission "Storage Object User"?
# 
# **Yes, but with a catch.** If you are using **Vertex AI Workbench Instances**, the permissions are typically tied to the **Service Account** assigned to that instance, not just your personal user account.
# 
# | Permission / Role | What it allows |
# | --- | --- |
# | **Storage Object User** | **Recommended.** Allows you to read, write, and delete objects. This is the standard "working" role. |
# | **Storage Object Viewer** | **Read-only.** You can see and download files but cannot save your notebook outputs back to the bucket. |
# | **Storage Insights / Discovery** | To actually **see the list** of buckets in the UI (the "browse" feature), the service account often needs `storage.buckets.list` or the **Storage Admin** (at the project level) to populate the list. |
# 
# > [!IMPORTANT]
# > **Check the Service Account:** Go to the IAM page and look for the service account that your Workbench instance uses (often the `Compute Engine default service account` unless you specified a custom one). Grant the **Storage Object User** role to *that* service account.
# 
# ### Summary Checklist:
# 
# 1. **IAM:** Grant **Storage Object User** to the **Service Account** used by the Workbench instance.
# 2. **UI:** Check the **Cloud Storage tab** on the left sidebar in JupyterLab.
# 3. **Mounting:** Use the **Mount** button if you need the bucket to appear as a local directory.
# 
# **Would you like me to help you find the specific email of the Service Account your instance is using?**

# In[ ]:





# In[ ]:




