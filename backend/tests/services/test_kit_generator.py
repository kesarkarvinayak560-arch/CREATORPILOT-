from app.services.engines.kit_generator import LocalContentKitGenerator


def test_tags_are_unique_when_the_topic_is_the_niche() -> None:
    # The idea title "Indian history" reduces to the niche itself, which used to
    # produce "indian history" twice and a duplicate React key on the idea page.
    kit = LocalContentKitGenerator().generate_content_kit(
        idea_title="Indian history",
        idea_why="Fits what your audience already watches",
        niche="Indian history",
        language="Hinglish",
        goal="grow",
        best_time="Tue 18:00",
    )

    assert len(kit.tags) == len(set(kit.tags))
    assert kit.tags[0] == "indian history"
    assert "indian history hinglish" in kit.tags
