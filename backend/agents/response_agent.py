def response_agent(risk):
    level = risk["risk_level"]
    actions = {
        "CRITICAL": ["Stop the demonstration activity in the monitored test folder.", "Preserve the event log and note the affected file paths.", "If this is a real incident, isolate the affected device from shared networks using your organisation's incident process.", "Restore files only from a verified, clean backup after investigation."],
        "HIGH": ["Review the listed rename, delete and extension-change events.", "Identify which application or user initiated the bulk changes.", "Preserve the event log and verify that backups are available.", "Do not automatically delete or quarantine files based only on this score."],
        "MEDIUM": ["Review the unusual file events and confirm whether a legitimate bulk operation was running.", "Continue monitoring the test folder and compare with normal activity.", "Keep a separate backup of important files."],
        "LOW": ["No strong suspicious pattern was identified in the captured sample.", "Continue routine monitoring and maintain regular backups.", "Remember that a low score does not guarantee a device is clean."],
    }
    return {"recommended_actions": actions[level]}
