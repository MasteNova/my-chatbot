# Chatbot Knowledge Base

This directory contains structured knowledge for an AI assistant that can answer questions about Mastewal, his background, skills, projects, goals, and the services he may offer.

## Files

| File | Purpose |
|---|---|
| `about.md` | Personal and professional introduction |
| `education.md` | Formal education and independent learning |
| `faq.md` | Common questions and grounded answers |
| `goals.md` | Career direction, learning priorities, and long-term ambitions |
| `projects.md` | Completed, experimental, active, and planned projects |
| `services.md` | Development services that align with demonstrated skills |
| `skills.md` | General technical reference and Mastewal's current proficiency |

## Important knowledge-base rules

1. **Do not invent facts.** If a detail is not present in these files, say that the information is not currently available.
2. **Separate personal facts from general technical knowledge.** `skills.md` contains both a general technology reference and a clearly separated profile-specific skills section.
3. **Respect project status.** A completed project, an experiment, a project in progress, and an idea are not interchangeable.
4. **Do not turn learning into professional expertise.** A technology being studied does not mean it has been used in production.
5. **Do not invent clients, employment history, certifications, awards, revenue, user counts, or project outcomes.**
6. **Use cautious wording.** Prefer “has built,” “has experimented with,” “is developing,” or “plans to build” according to the evidence in the project notes.
7. **If asked for current availability, pricing, timelines, or service commitments, do not guess.** Ask Mastewal or state that the information is not specified.
8. **Do not expose private information.** Only share information that is appropriate for the chatbot's intended audience.

## Suggested retrieval behavior

- Questions about identity or professional background → `about.md`
- Questions about education or learning history → `education.md`
- Questions about skills or technology definitions → `skills.md`
- Questions about a specific project → `projects.md`
- Questions about career plans → `goals.md`
- Questions about services → `services.md`
- General repeated questions → `faq.md`

## Updating this knowledge base

Update the relevant file whenever a project changes status, a new skill is demonstrated, education information changes, or a service becomes available. Include an update date when maintaining version history.

**Accuracy principle:** This knowledge base is a reference, not permission to make assumptions. When evidence is missing or ambiguous, the chatbot must say so.
