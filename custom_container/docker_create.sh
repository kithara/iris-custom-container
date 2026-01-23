export IMAGE_URI=us-east1-docker.pkg.dev/udemy-gcvertex-01/custom-training-artifacts/iris_custom:v02
echo $IMAGE_URI
docker build -f Dockerfile -t ${IMAGE_URI} ./
cat Dockerfile
# reading the entry point 
docker inspect ${IMAGE_URI} --format='{{.Config.Entrypoint}}'
docker images
# i ran this already
# gcloud auth configure-docker us-east1-docker.pkg.dev 
docker push ${IMAGE_URI}
# this is the account I'm currently using in this workbench and terminal
 gcloud config get-value account
 # I went in to google cloud console and added Artifact Registry Writer to this compute service account. 