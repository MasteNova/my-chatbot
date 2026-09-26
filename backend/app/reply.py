def get_reply(message: str) -> str:
    """
    Temporary hardcoded reply logic.

    This mirrors the fake reply function that previously lived in the frontend.
    It will be replaced by a real LLM call in Phase 4.
    """
    q = message.lower()

    if "project" in q:
        return (
            "Mastewal has built projects across several areas, including Campus "
            "Gig, several e-commerce applications, Kikis Store, a hotel system, "
            "LifePilot, and Mini Jarvis."
        )

    if "tech" in q or "stack" in q:
        return (
            "He works mostly with JavaScript, React, Next.js, Node.js, "
            "Express.js, Python, FastAPI, PostgreSQL, and MongoDB, with a "
            "growing focus on LLMs and RAG."
        )

    if "study" in q or "school" in q or "education" in q:
        return (
            "He is currently studying Software Engineering at Arba Minch "
            "Institute of Technology, and learning AI application engineering "
            "on the side."
        )

    if "hire" in q or "contact" in q or "work" in q:
        return (
            "Yes — he's open to opportunities. You can reach him at "
            "realmasmol@gmail.com."
        )

    return (
        "I don't have that information yet. Once the real knowledge base is "
        "connected, I'll be able to answer properly."
    )
    