# Usage: make push DOCKERHUB_USER=yourname
DOCKERHUB_USER ?= $(shell grep -s DOCKERHUB_USER .env | cut -d= -f2)
IMAGE ?= $(DOCKERHUB_USER)/aikido-container-demo
TAG ?= latest

.PHONY: build push run stop logs test clean

build:  ## Build locally for your machine's arch
	docker build -t $(IMAGE):$(TAG) .

push:   ## Build linux/amd64 and push to Docker Hub (what Aikido scans)
	docker buildx build --platform linux/amd64 -t $(IMAGE):$(TAG) --push .

run:    ## Run locally on http://localhost:8000
	-docker rm -f aikido-demo 2>/dev/null
	docker run -d --name aikido-demo -p 127.0.0.1:8000:8000 $(IMAGE):$(TAG)

stop:
	docker rm -f aikido-demo

logs:
	docker logs -f aikido-demo

test:   ## Smoke-test the running container
	curl -s http://localhost:8000/ && echo
	curl -s "http://localhost:8000/invoices?customer=acme" && echo
