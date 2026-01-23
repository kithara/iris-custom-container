FROM python:3.7-buster
WORKDIR /root
COPY Training.py /root/Training.py
COPY requirements.txt /root/requirements.txt
RUN pip install -r /root/requirements.txt
ENTRYPOINT ["python", "Training.py"]
