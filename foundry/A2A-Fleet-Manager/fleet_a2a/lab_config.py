TENANT_ID = "<tenant-id>"

# Use the full project HTTPS endpoint, its ARM Resource ID, and the model
# deployment name, not the model catalog name. C is needed only for Step 6.
PROJECTS = {
    "A": (
        "https://<account>.services.ai.azure.com/api/projects/<project-a>",
        "/subscriptions/<subscription>/resourceGroups/<group>/providers/"
        "Microsoft.CognitiveServices/accounts/<account>/projects/<project-a>",
        "lab-fleet-ops",
        "<model-deployment-a>",
    ),
    "B": (
        "https://<account>.services.ai.azure.com/api/projects/<project-b>",
        "/subscriptions/<subscription>/resourceGroups/<group>/providers/"
        "Microsoft.CognitiveServices/accounts/<account>/projects/<project-b>",
        "lab-service-cost",
        "<model-deployment-b>",
    ),
    "C": (
        "https://<account>.services.ai.azure.com/api/projects/<project-c>",
        "/subscriptions/<subscription>/resourceGroups/<group>/providers/"
        "Microsoft.CognitiveServices/accounts/<account>/projects/<project-c>",
        "lab-inspection-evidence",
        "<model-deployment-c>",
    ),
}

# Names you choose, or exact names of existing connections in the caller's project.
CONNECTIONS = {
    "AB": "to-lab-service-cost",
    "BA": "to-lab-fleet-ops",
    "AC": "to-lab-inspection-evidence",
}
