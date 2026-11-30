param(
    [Parameter(Mandatory = $true)][string]$DockerHubUsername,
    [string]$ImageTag = "latest"
)

$ErrorActionPreference = "Stop"
$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..\..")

Write-Host "Building $DockerHubUsername/campus-food-backend:$ImageTag..."
docker build -t "$DockerHubUsername/campus-food-backend:$ImageTag" (Join-Path $RootDir "services\food")

Write-Host "Building $DockerHubUsername/campus-food-frontend:$ImageTag..."
docker build -t "$DockerHubUsername/campus-food-frontend:$ImageTag" (Join-Path $RootDir "frontend")

Write-Host "Pushing images to Docker Hub (ensure 'docker login' is completed)..."
docker push "$DockerHubUsername/campus-food-backend:$ImageTag"
docker push "$DockerHubUsername/campus-food-frontend:$ImageTag"

Write-Host "Docker Hub publish complete."
