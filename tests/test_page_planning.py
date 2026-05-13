from app.models import AppConfig
from app.services.planner import BookPlanner


def test_planner_generates_large_blueprint() -> None:
    config = AppConfig()
    blueprint = BookPlanner(config).build_blueprint("A giant science fantasy saga about time merchants.")
    assert blueprint.target_words == config.generation.target_pages * config.generation.words_per_page
    assert len(blueprint.chapters) >= config.generation.min_chapters
    assert blueprint.chapters[0].section_briefs
