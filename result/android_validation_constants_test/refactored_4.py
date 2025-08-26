from __future__ import annotations

from core import android_validation_constants
from core.constants import constants
from core.tests import test_utils


class AndroidValidationConstantsTest(test_utils.GenericTestBase):
    """Tests verifying the character limits."""

    def test_that_character_limits_in_both_files_are_equal(self) -> None:
        character_limit_attributes = [
            'MAX_CHARS_IN_ABBREV_TOPIC_NAME',
            'MAX_CHARS_IN_TOPIC_NAME',
            'MAX_CHARS_IN_TOPIC_DESCRIPTION',
            'MAX_CHARS_IN_SUBTOPIC_TITLE',
            'MAX_CHARS_IN_SKILL_DESCRIPTION',
            'MAX_CHARS_IN_STORY_TITLE',
            'MAX_CHARS_IN_EXPLORATION_TITLE',
            'MAX_CHARS_IN_CHAPTER_DESCRIPTION',
            'MAX_CHARS_IN_MISCONCEPTION_NAME',
            'MAX_CHARS_IN_STORY_DESCRIPTION'
        ]

        for attr in character_limit_attributes:
            self.assertEqual(
                getattr(android_validation_constants, attr),
                getattr(constants, attr)
            )

    def test_exploration_constants_in_both_files_are_equal(self) -> None:
        interaction_ids_in_constants = [
            interaction_id
            for obj in constants.ALLOWED_EXPLORATION_IN_STORY_INTERACTION_CATEGORIES
            for interaction_id in obj['interaction_ids']
        ]

        language_ids_in_constants = [
            obj['code']
            for obj in constants.SUPPORTED_CONTENT_LANGUAGES_FOR_ANDROID
        ]

        self.assertItemsEqual(
            interaction_ids_in_constants,
            android_validation_constants.VALID_INTERACTION_IDS
        )
        self.assertItemsEqual(
            constants.VALID_RTE_COMPONENTS_FOR_ANDROID,
            android_validation_constants.VALID_RTE_COMPONENTS
        )
        self.assertItemsEqual(
            language_ids_in_constants,
            android_validation_constants.SUPPORTED_LANGUAGES
        )
