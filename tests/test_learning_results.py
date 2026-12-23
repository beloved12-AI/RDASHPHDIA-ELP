import unittest
import uuid
from pathlib import Path

from app.api.schemas import CourseCreate, LearnerCreate, LearningEvent
from app.services.learning import LearningService


class LearningResultsTests(unittest.TestCase):
    def setUp(self):
        database = Path.cwd() / ("test-" + uuid.uuid4().hex + ".db")
        self.addCleanup(database.unlink, missing_ok=True)
        self.service = LearningService(str(database))
        self.service.create_learner(LearnerCreate(
            learner_id="demo", role="Analyst",
            skills={"analysis": 0.2, "writing": 0.4},
            required_skills={"analysis": 0.8, "writing": 0.8},
        ))

    def course(self, course_id, skills, **kwargs):
        self.service.create_course(CourseCreate(
            course_id=course_id, title=course_id, skills=skills, **kwargs
        ))

    def test_no_requirements_is_not_full_compliance(self):
        result = self.service.compliance("demo")
        self.assertIsNone(result["completion_rate"])
        self.assertEqual(result["status"], "no_requirements")

    def test_required_completion_rate_and_recommendations(self):
        self.course("required", [], mandatory_for_roles=["analyst"])
        self.course("required-all", ["analysis"], mandatory_for_all=True)
        self.course("wide", ["analysis", "writing"])
        self.course("narrow", ["analysis"])
        self.course("irrelevant", ["other"])
        results = self.service.recommendations("demo", 20)["recommendations"]
        ids = [item["course_id"] for item in results]
        self.assertEqual(set(ids[:2]), {"required", "required-all"})
        self.assertLess(ids.index("wide"), ids.index("narrow"))
        self.assertNotIn("irrelevant", ids)
        self.assertTrue(next(item for item in results if item["course_id"] == "wide")["skill_gaps"])
        self.service.record_event(LearningEvent(
            event_id="e1", learner_id="demo", event_type="course_completed",
            course_id="required-all", skill_scores={"analysis": 0.8},
        ))
        compliance = self.service.compliance("demo")
        self.assertEqual(compliance["completion_rate"], 0.5)
        self.assertEqual(compliance["completed_count"], 1)
        self.assertEqual(compliance["outstanding"], ["required"])
        updated = self.service.recommendations("demo", 20)["recommendations"]
        self.assertNotIn("required-all", [item["course_id"] for item in updated])
        self.assertTrue(all("analysis" not in item["skill_ids"] for item in updated))

    def test_uncovered_skill_has_practice_plan(self):
        results = self.service.recommendations("demo")["recommendations"]
        self.assertEqual({item["kind"] for item in results}, {"practice_plan"})
        self.assertTrue(all(item["next_step"] for item in results))


if __name__ == "__main__":
    unittest.main()
