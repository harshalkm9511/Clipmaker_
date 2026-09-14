import unittest

from app.services.reframing.crop_path import generate_crop_expression


class CropPathTests(unittest.TestCase):
    def test_empty_track_returns_center_crop(self):
        expression = generate_crop_expression([], 1920, 1080)

        self.assertEqual(expression, "crop=607:1080:(in_w-out_w)/2:0")

    def test_one_keyframe_returns_static_crop(self):
        expression = generate_crop_expression([{"time": 4.0, "x": 0.5}], 1920, 1080)

        self.assertEqual(expression, "crop=607:1080:656:0")

    def test_small_track_returns_dynamic_expression(self):
        expression = generate_crop_expression(
            [
                {"time": 0.0, "x": 0.25},
                {"time": 1.0, "x": 0.75},
            ],
            1920,
            1080,
        )

        self.assertIn("if(lt(t,1.00)", expression)
        self.assertEqual(expression.count("("), expression.count(")"))

    def test_long_track_is_reduced_to_thirty_keyframes(self):
        track = [{"time": float(index), "x": index / 100} for index in range(101)]
        original_track = [point.copy() for point in track]

        expression = generate_crop_expression(track, 1920, 1080)

        self.assertEqual(track, original_track)
        self.assertLessEqual(expression.count("if("), 29)
        self.assertEqual(expression.count("("), expression.count(")"))

    def test_generated_expression_has_balanced_parentheses(self):
        expression = generate_crop_expression(
            [{"time": float(index), "x": 0.5} for index in range(35)],
            1920,
            1080,
        )

        self.assertEqual(expression.count("("), expression.count(")"))


if __name__ == "__main__":
    unittest.main()
