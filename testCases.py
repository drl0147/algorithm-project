import random
import unittest
import algorithm_project as project

#the test cases are generated here
def generate_test_cases():
    #predefined test cases
    cases = {
        "Random": [8, 6, 7, 5, 3, 9],
        "Already sorted": [1, 2, 3, 4, 5],
        "Reverse sorted": [5, 4, 3, 2, 1],
        "Empty list": [],
        "Single integer": [8],
        "Duplicate integer": [3, 1, 4, 3, 5],
        "Repeated integer": [5, 5, 5, 5, 5],
        "Negative integer": [5, -4, 3, -2, 1],
        "Mixed integers": [-10, 8, 0, -3, 10]
    }

    #creates random number generator with a fixed seed
    rng = random.Random(10)
    #performs 100 random test cases
    for i in range(100):
        #generates list between size 0 to 40
        size = rng.randint(0, 40)
        #creates test case with integers between -100 to 100
        cases[f"Random Case {i+1}"] = [
            rng.randint(-100, 100)
            for _ in range(size)
        ]

    return cases

#the testSortingAlgorithm class verifies that every algorithm sorts correctly
class testSortingAlgorithm(unittest.TestCase):
    def test_algorithms(self):
        test_cases = generate_test_cases()

        #tests all five sorting algorithms and input cases
        for algorithm_name in project.ALGORITHMS:
            for case_name, data in test_cases.items():
                with self.subTest(algorithm = algorithm_name, case = case_name):
                    #stores original input
                    original = data.copy()
                    expected = sorted(data)

                    #runs the sorting algorithm
                    result, stats = project.run_to_end(algorithm_name, data)

                    #checks if sorting is correct and that the original was not
                    self.assertEqual(result, expected)
                    self.assertEqual(data, original)

                    #verifies sorting stats
                    for key in ("comparisons", "swaps", "writes", "peak_aux"):
                        self.assertIsInstance(stats[key], int)
                        self.assertGreaterEqual(stats[key], 0)
#runs the sorting test
if __name__ == "__main__":
    unittest.main(verbosity=3)