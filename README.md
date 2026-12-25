# Kubernetes release and rollback lab

Observe what happens when a replacement pod starts but fails readiness. Three replicas serve HTTP. Rolling updates allow one extra pod and zero unavailable replicas. The disruption budget targets at least two available pods during voluntary evictions.

## Local check

    python -m unittest -v
    python app.py

Open http://localhost:8080/ready and /live. Stop with Ctrl+C. The tests start a real loopback server and simulate failed readiness.

## Failure drill

Use Docker, kind and kubectl on a disposable workstation. The commands explicitly target a new local cluster.

    kind create cluster --name release-demo
    docker build -t release-lab:v1 .
    kind load docker-image release-lab:v1 --name release-demo
    kubectl --context kind-release-demo apply -f release.yaml
    kubectl --context kind-release-demo rollout status deploy/release-lab --timeout=180s
    kubectl --context kind-release-demo set env deploy/release-lab READY=no VERSION=v2
    kubectl --context kind-release-demo get pods -w

Wait for a new pod showing 0/1 ready. Press Ctrl+C and inspect the readiness failure. The old replicas should remain available if the cluster has capacity and they stay healthy. This drill changes environment variables on the same image.

    kubectl --context kind-release-demo describe pods -l app=release-lab
    kubectl --context kind-release-demo rollout undo deploy/release-lab
    kubectl --context kind-release-demo rollout status deploy/release-lab --timeout=180s
    kubectl --context kind-release-demo get endpointslices -l kubernetes.io/service-name=release-lab
    kind delete cluster --name release-demo

Check that three endpoints are ready before cleanup. In a real release, verify request latency and errors as well. A successful rollout alone cannot prove uninterrupted service.
