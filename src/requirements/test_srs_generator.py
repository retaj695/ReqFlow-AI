


from schemas import RequirementData
from srs_generator import generate_srs


data = RequirementData(
    project_overview={
        "name": "Library System",
        "description": "A system for managing library operations"
    },

    stakeholders=[
        {
            "name": "Library Admin",
            "role": "System Administrator"
        }
    ],

    functional_requirements=[
        {
            "id": "FR-01",
            "description": "User can log in",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        },
        {
            "id": "FR-02",
            "description": "AI suggested book recommendations",
            "priority": "Medium",
            "source": "ai_suggestion",
            "confirmation_status": "pending_confirmation"
        }
    ],

    non_functional_requirements=[
        {
            "id": "NFR-01",
            "description": "System responds within two seconds",
            "priority": "High",
            "source": "client",
            "confirmation_status": "confirmed"
        }
    ],

    technical_constraints=[
        {
            "id": "TC-01",
            "description": "The system must use Python",
            "source": "client",
            "confirmation_status": "confirmed"
        },
        {
            "id": "TC-02",
            "description": "AI suggested using MongoDB",
            "source": "ai_suggestion",
            "confirmation_status": "pending_confirmation"
        }
    ]
)


# Generate SRS
srs = generate_srs(data)

print(srs)


# Check generated document
print("\n--- Test Results ---")

# Test 1: Confirmed requirement
if "User can log in" in srs:
    print("Test 1 - Confirmed requirement: PASS")
else:
    print("Test 1 - Confirmed requirement: FAIL")


# Test 2: AI suggestion excluded
if "AI suggested book recommendations" not in srs:
    print("Test 2 - AI suggestion excluded: PASS")
else:
    print("Test 2 - AI suggestion excluded: FAIL")


# Test 3: Stakeholder included
if "Library Admin" in srs:
    print("Test 3 - Stakeholder included: PASS")
else:
    print("Test 3 - Stakeholder included: FAIL")


# Test 4: Confirmed technical constraint included
if "The system must use Python" in srs:
    print("Test 4 - Confirmed technical constraint: PASS")
else:
    print("Test 4 - Confirmed technical constraint: FAIL")


# Test 5: AI technical constraint excluded
if "AI suggested using MongoDB" not in srs:
    print("Test 5 - AI technical constraint excluded: PASS")
else:
    print("Test 5 - AI technical constraint excluded: FAIL")


# Test 6: Technical constraint ID included
if "TC-01" in srs:
    print("Test 6 - Technical constraint ID: PASS")
else:
    print("Test 6 - Technical constraint ID: FAIL")
