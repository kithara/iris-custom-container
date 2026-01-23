#!/bin/bash
echo "Let's test inference on my iris custom built model"
ENDPOINT_ID="7345197269404090368"
PROJECT_ID="1062955626731"
INPUT_DATA_FILE="iris_test01.json"
curl \
-X POST \
-H "Authorization: Bearer $(gcloud auth print-access-token)" \
-H "Content-Type: application/json" \
"https://us-east1-aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/us-east1/endpoints/${ENDPOINT_ID}:predict" \
-d "@${INPUT_DATA_FILE}"

