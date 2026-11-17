
from schemas import RequirementData

data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing libraries"
    },
    functional_requirements=[
        {
            "id": "FR-01",
            "description": "User can log in",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ]
)

print(data.model_dump_json(indent=4))
