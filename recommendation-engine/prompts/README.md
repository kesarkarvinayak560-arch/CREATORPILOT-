# Prompt templates

Versioned templates loaded by `llm_gateway.PromptManager`. Each file has
front matter (`name`, `version`, `system`) and a body that uses `$variable`
placeholders. Bump `version` whenever the wording changes so cached answers
are not reused and evaluations can compare versions.

Every prompt asks for JSON that matches a Pydantic schema in the caller; the
gateway sends that schema as a structured-output format and validates the
reply, falling back to rule-based output if validation fails.
