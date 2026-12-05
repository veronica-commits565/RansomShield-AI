from generative_ai.gemini_config import generate_response

from generative_ai.prompt_templates import (
    create_threat_prompt
)


def explain_threat(threat):

    prompt = create_threat_prompt(threat)

    return generate_response(prompt)